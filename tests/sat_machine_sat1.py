"""Machine checks of the five Math items of the sat-1 pilot: each key recomputed by two methods.

`python tests/sat_machine_sat1.py` prints the `machine` records the ledger holds (`--ledger` the
whole ledger, `--write` as well writes `reviews/sat/sat-1/drafts.yaml`); the test in
`tests/test_sat_machine_sat1.py` compares them with `reviews/sat/sat-1/drafts.yaml`.

Each check reads the item record and decides the key from the mathematics, not from the planned
key. The numeric inputs come from the record's `params` (decision D3 of #336, as in the Calculus
BC checks): `inputs()` runs the validator's `param_problems` first, requires the exact `task` and
`bindings` this check reads, and takes every number from the params, so a coefficient changed in
the stem, the figure or the params alone fails the check itself. Two methods per item share no code:

* q02 (`structural`): an exact fit through the marked points of the graph against the expansion of
  each option, then the evaluation of each option and of the figure's curve at the marked points
  through the calculator's expression parser. The drawn SVG is read back by `sat_figures`.
* q06, q09, q16 (`exact`): exact rational arithmetic by two routes (a scan, a closed form).
* q14 (`exact`): the 20 values listed and sorted, then cumulative counts and a weighted sum.
* the other 17 items of module m1 (`exact`): each key by two routes that share no code, for example
  a closed form and a scan of whole numbers, or the means of a scatterplot and the normal
  equations. A figure is read back from its SVG first; a geometry figure (q04, q19) is also
  checked against its own coordinates, so a label cannot say what the drawing does not (the
  shoelace formula for the polygon of q04, a cross product at B for q19). Every named wrong value
  or option of every item is reproduced from the same params, and a student-produced response gets
  its accepted forms.

A student-produced response also gets its accepted forms: the key is an exact rational, the
spellings that earn it are enumerated by `sat_machine_lib` (two derivations that agree), and every
named wrong value is shown not to earn the key.
"""

from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import sat_machine_lib as lib
import yaml
from apcy import bc_calc_expr, bc_items, sat_drafts, sat_figures, sat_items
from apcy.yamlio import load_yaml

ITEMS = Path("items/sat/sat-1")
LEDGER = Path("reviews/sat/sat-1/drafts.yaml")
BLUEPRINT = Path("blueprints/sat/sat-1.yaml")
AUTHOR = {"model": "claude-sonnet-5-5", "family": "claude", "line": "claude-sonnet"}


class CheckFailure(AssertionError):
    """A recomputation disagrees with the item."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailure(message)


def load(item: str) -> dict[str, Any]:
    return yaml.safe_load((ITEMS / f"{item}.yaml").read_text(encoding="utf-8"))


def spec_of(item: dict[str, Any]) -> dict[str, Any]:
    return yaml.safe_load((ITEMS / item["figure"]["spec"]).read_text(encoding="utf-8"))


Binding = tuple[str, str, str]


def bound(kind: str, text: str, at: str = "") -> Binding:
    return (kind, at, text)


def inputs(item: dict[str, Any], *names: str, task: str, bindings: list[Binding]) -> list[Fraction]:
    """The params `names` of the item, after the validator's own check of the params against the
    stem and the figure, and after requiring the task and bindings this check reads."""
    problems = bc_items.param_problems(item, ITEMS, sat_figures.figure_input_map)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    need(item["task"] == task, f"the task is {item['task']!r}, not {task!r}")
    have = sorted((b["in"], b.get("at", ""), b["text"]) for b in item["bindings"])
    need(have == sorted(bindings), f"the bindings differ from the ones this check reads: {have}")
    values = bc_items.param_values(item)
    missing = [n for n in names if n not in values]
    need(not missing, f"{item['id']} has no param {', '.join(missing)}")
    return [values[n] for n in names]


def record(
    kind: str, reference: str, methods: list[str], key: list[Fraction] | None = None
) -> dict[str, Any]:
    """A ledger `machine` record; a passing check never writes `fail`."""
    return {
        "kind": kind,
        "methods": methods,
        "reference": reference,
        "accepted_forms": [] if key is None else sorted({f for k in key for f in lib.forms_of(k)}),
        "distractors": "reproduced",
        "result": "pass",
    }


def numeric_options(item: dict[str, Any]) -> dict[str, Fraction]:
    texts = {k: bc_items.plain_option(v) for k, v in item["options"].items()}
    need(
        all(re.fullmatch(r"-?\d+(\.\d+)?", t) for t in texts.values()),
        f"the options are not plain numbers: {texts}",
    )
    need(len({len(t.partition(".")[2]) for t in texts.values()}) == 1, f"decimals differ: {texts}")
    return {k: Fraction(t) for k, t in texts.items()}


def keyed(item: dict[str, Any], matching: list[str]) -> None:
    need(
        matching == [item["key"]], f"the keyed option is {matching}, the record says {item['key']}"
    )


def named_wrong(item: dict[str, Any]) -> dict[str, str]:
    """The named wrong value or option of each distractor: {error slug: value text or letter}."""
    return {d["error"]: d.get("value", d.get("option")) for d in item["distractors"]}


def entry_checks(item: dict[str, Any], values: list[Fraction]) -> list[Fraction]:
    """An spr item: the key is exactly the values given, two derivations of its accepted forms
    agree, the key's own spelling is accepted and every named wrong value is refused."""
    key = [lib.parse(text) for text in item["key"]]
    need(all(v is not None for v in key), f"a key is not an exact entry: {item['key']}")
    need(
        key == values,
        f"the keys {[str(k) for k in key]} are not the computed {[str(v) for v in values]}",
    )
    for k in key:
        need(
            lib.accepted_spellings(k) == lib.accepted_spellings(k, lib.values_by_places),
            f"the two derivations of the forms of {k} disagree",
        )
        need(
            all(lib.accepts(text, k, lib.values_by_digit_cut(k)) for text in item["key"]),
            f"{item['key']} is not accepted",
        )
    for error, text in named_wrong(item).items():
        wrong = lib.parse(text)
        need(wrong is not None, f"{error}: {text} is not an entry")
        need(
            all(not lib.accepts(text, k, lib.values_by_digit_cut(k)) for k in key),
            f"{error}: {text} would be accepted",
        )
    return key


# -- q02: a quadratic from its graph ---------------------------------------------------------------

Q02_TASK = r"Which of the following is an equation of \(f\)?"
Q02_BINDINGS = [
    bound("figure", "(x-<<h>>)^<<power>>-<<k>>", "curves.f.expr"),
    bound("figure", "y = f(x)", "curves.f.label"),
]
OPTION_FORM = re.compile(r"\\\(f\(x\) = (-?)\(x ([+-]) (\d+)\)\^2 ([+-]) (\d+)\\\)")


def poly_from_option(text: str) -> tuple[Fraction, Fraction, Fraction]:
    """a x^2 + b x + c of an option written `±(x ± h)^2 ± k`, expanded by hand."""
    match = OPTION_FORM.fullmatch(text)
    need(match is not None, f"the option {text!r} is not of the form this check reads")
    sign, hs, h, ks, k = match.groups()
    a = Fraction(-1 if sign else 1)
    shift = Fraction(int(h)) * (1 if hs == "+" else -1)  # (x + shift)
    rise = Fraction(int(k)) * (1 if ks == "+" else -1)
    return a, 2 * a * shift, a * shift * shift + rise


def lagrange(points: list[tuple[int, int]]) -> tuple[Fraction, Fraction, Fraction]:
    """The quadratic through three points, exactly (Newton divided differences)."""
    (x0, y0), (x1, y1), (x2, y2) = points
    d1 = Fraction(y1 - y0, x1 - x0)
    d2 = Fraction(y2 - y1, x2 - x1)
    a = (d2 - d1) / (x2 - x0)
    b = d1 - a * (x0 + x1)
    c = y0 - a * x0 * x0 - b * x0
    return a, b, c


def check_q02() -> dict[str, Any]:
    item = load("sat-1-m1-q02")
    h, power, k = inputs(item, "h", "power", "k", task=Q02_TASK, bindings=Q02_BINDINGS)
    spec = spec_of(item)
    need(
        spec["curves"][0]["expr"] == f"(x-{h})^{power}-{k}",
        "the figure's curve is not the one the params give",
    )
    need(power == 2, "this check reads a quadratic")
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    marked = [(int(p["x"]), int(p["y"])) for p in spec["points"]]
    # Method 1: the exact quadratic through three marked points, the other two on it, against the
    # expansion of each option.
    fit = lagrange(marked[:3])
    need(
        all(fit[0] * x * x + fit[1] * x + fit[2] == y for x, y in marked),
        "the marked points are not on one quadratic",
    )
    by_fit = [letter for letter, text in item["options"].items() if poly_from_option(text) == fit]
    keyed(item, by_fit)
    # Method 2: each option and the curve of the figure evaluated at every marked point by the
    # calculator's parser.
    curve = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    need(all(curve(x) == y for x, y in marked), "the figure's curve misses a marked point")
    by_eval = []
    for letter, text in item["options"].items():
        body = text.removeprefix(r"\(f(x) = ").removesuffix(r"\)")
        function = bc_calc_expr.compile_expr(body)
        if all(function(x) == y for x, y in marked):
            by_eval.append(letter)
    keyed(item, by_eval)
    # The distractors are the key with one sign changed: horizontal shift, vertical shift, opening.
    wrong = named_wrong(item)
    a, b, c = fit
    key = poly_from_option(item["options"][item["key"]])
    built = {
        "horizontal-shift-sign": (
            a,
            -b,
            c,
        ),  # x + 1 for x - 1: the same vertex height, mirrored in x
        "vertical-shift-sign": (a, b, c + 8),  # the constant 4 for -4
        "opening-direction": (-a, -b, -c - 2 * k),  # -(x - h)^2 - k: the leading sign
    }
    for error, expected in built.items():
        letter = wrong[error]
        need(
            poly_from_option(item["options"][letter]) == expected,
            f"{error}: option {letter} is not the {error} of the key",
        )
    need(key == fit, "the key is not the fit")
    return record(
        "structural",
        f"vertex ({int(h)}, -{int(k)}), opens upward",
        ["exact fit through the marked points", "options evaluated at the marked points"],
    )


# -- q06: the width of a rectangle -----------------------------------------------------------------

Q06_TASK = "What is the width, in inches, of the panel?"
Q06_BINDINGS = [
    bound("stem", "is <<extra>> inches more than its width"),
    bound("stem", "the area of the panel is <<area>> square inches"),
]


def check_q06() -> dict[str, Any]:
    item = load("sat-1-m1-q06")
    extra, area = inputs(item, "extra", "area", task=Q06_TASK, bindings=Q06_BINDINGS)
    # Method 1: scan every whole width up to the area.
    scan = [Fraction(w) for w in range(1, int(area) + 1) if w * (w + extra) == area]
    need(len(scan) == 1, f"the scan finds {scan}")
    # Method 2: the quadratic formula with an exact square root of the discriminant.
    discriminant = extra * extra + 4 * area
    root = _exact_sqrt(discriminant)
    positive = (-extra + root) / 2
    negative = (-extra - root) / 2
    need(scan == [positive], f"the scan {scan} and the formula {positive} disagree")
    key = entry_checks(item, [positive])
    wrong = named_wrong(item)
    need(
        lib.parse(wrong["reports-length"]) == positive + extra,
        "reports-length is not the width plus the extra",
    )
    need(
        lib.parse(wrong["keeps-negative-root"]) == negative,
        "keeps-negative-root is not the other root",
    )
    need(
        lib.parse(wrong["subtracts-offset-from-area"]) == area - extra,
        "subtracts-offset-from-area is not the area less the extra",
    )
    return record(
        "exact",
        f"w({int(extra)} more than w) = {int(area)}, w = {key[0]}",
        ["scan of whole widths", "quadratic formula, exact root"],
        key,
    )


def _exact_sqrt(value: Fraction) -> Fraction:
    """The square root of a perfect square, or a CheckFailure."""
    n = int(value)
    need(n == value and n >= 0, f"{value} is not a whole number")
    root = 0
    while root * root < n:
        root += 1
    need(root * root == n, f"{value} is not a perfect square: the key would be irrational")
    return Fraction(root)


# -- q09: undo two percent changes -----------------------------------------------------------------

Q09_TASK = "What was the price of the camera, in dollars, before the increase?"
Q09_BINDINGS = [
    bound("stem", "raises the price of a mirrorless camera by <<raise>>%"),
    bound("stem", "lowers the new price by <<cut>>%"),
    bound("stem", "the sale price is <<sale>> dollars"),
    bound("path", "<<sale>>/0.75/1.2"),
]


def check_q09() -> dict[str, Any]:
    item = load("sat-1-m1-q09")
    raised, cut, sale = inputs(item, "raise", "cut", "sale", task=Q09_TASK, bindings=Q09_BINDINGS)
    up = 1 + raised / 100
    down = 1 - cut / 100
    # Method 1: divide the sale price by each factor in turn, last change first.
    by_division = sale / down / up
    # Method 2: apply both changes to the answer and see the sale price come back, and be the only
    # price on the half-dollar grid that does.
    need(by_division * up * down == sale, "the price does not return the sale price")
    grid = [Fraction(n, 2) for n in range(1, 2001) if Fraction(n, 2) * up * down == sale]
    need(grid == [by_division], f"the grid finds {grid}")
    key = entry_checks(item, [by_division])
    wrong = named_wrong(item)
    undone_cut = sale / down
    need(
        lib.parse(wrong["undoes-only-the-sale-cut"]) == undone_cut,
        "undoes-only-the-sale-cut is not the sale price over 0.75",
    )
    need(
        lib.parse(wrong["undoes-increase-by-taking-off-percent"])
        == undone_cut * (1 - raised / 100),
        "undoes-increase-by-taking-off-percent is not 0.8 of that",
    )
    need(
        lib.parse(wrong["divides-by-decrease-factor"]) == undone_cut / (1 - raised / 100),
        "divides-by-decrease-factor is not that over 0.8",
    )
    # The calculator path: the expression the item gives, evaluated by the calculator's parser.
    step = item["calculator_path"][0]
    need(step["op"] == "evaluate", "the calculator step is not an evaluation")
    result = bc_calc_expr.compile_expr(step["expr"])(0.0)
    need(
        abs(result - float(by_division)) < 1e-9 and Fraction(str(step["reads"])) == by_division,
        "the calculator path does not read the key",
    )
    return record(
        "exact",
        f"{float(sale):g} / 0.75 / 1.2 = {float(key[0]):g}",
        ["division by each factor, last change first", "forward check on the half-dollar grid"],
        key,
    )


# -- q14: mean and median from a bar graph ---------------------------------------------------------

Q14_TASK = (
    "What is the positive difference between the mean and the median number of books read "
    "by these students?"
)
Q14_BINDINGS = [
    bound("stem", "each of <<students>> students read in a school reading challenge"),
    bound("figure", "Number of students by books read", "title"),
    bound("figure", "Books read", "x_label"),
    bound("figure", "Number of students", "y_label"),
    bound("figure", "<<cat0>>, <<cat1>>, <<cat2>>, <<cat3>>, <<cat4>>, <<cat5>>", "categories"),
    bound("figure", "Students", "series.students.label"),
    bound(
        "figure",
        "<<count0>>, <<count1>>, <<count2>>, <<count3>>, <<count4>>, <<count5>>",
        "series.students.values",
    ),
    bound(
        "path",
        "(<<cat0>>*<<count0>>+<<cat1>>*<<count1>>+<<cat2>>*<<count2>>+<<cat3>>*<<count3>>+<<cat4>>*<<count4>>+<<cat5>>*<<count5>>)/<<students>>",
    ),
]


def check_q14() -> dict[str, Any]:
    item = load("sat-1-m1-q14")
    names = ["students", *[f"cat{i}" for i in range(6)], *[f"count{i}" for i in range(6)]]
    values = inputs(item, *names, task=Q14_TASK, bindings=Q14_BINDINGS)
    students, cats, counts = values[0], values[1:7], values[7:13]
    spec = spec_of(item)
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    need(
        [Fraction(c) for c in spec["categories"]] == cats,
        "the figure's categories are not the params",
    )
    need(
        [Fraction(v) for v in spec["series"][0]["values"]] == counts,
        "the figure's bars are not the params",
    )
    need(sum(counts) == students, "the bars do not add to the number of students")
    # Method 1: list every student's value, sort, take the mean and the middle pair.
    everyone = sorted(
        cat for cat, count in zip(cats, counts, strict=True) for _ in range(int(count))
    )
    mean_listed = sum(everyone) / len(everyone)
    median_listed = (everyone[len(everyone) // 2 - 1] + everyone[len(everyone) // 2]) / 2
    # Method 2: weighted sum for the mean; cumulative counts for the two middle positions.
    mean_weighted = sum(cat * count for cat, count in zip(cats, counts, strict=True)) / students

    def at_position(position: int) -> Fraction:
        running = Fraction(0)
        for cat, count in zip(cats, counts, strict=True):
            running += count
            if running >= position:
                return cat
        raise CheckFailure("position beyond the data")

    median_cumulative = (at_position(int(students) // 2) + at_position(int(students) // 2 + 1)) / 2
    need(
        mean_listed == mean_weighted and median_listed == median_cumulative,
        "the two methods disagree",
    )
    difference = abs(mean_weighted - median_cumulative)
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == difference])
    wrong = named_wrong(item)
    median_values = {at_position(int(students) // 2), at_position(int(students) // 2 + 1)}
    need(
        options[wrong["median-from-11th-value"]]
        == abs(mean_weighted - at_position(int(students) // 2 + 1)),
        "median-from-11th-value does not use the 11th value",
    )
    need(
        options[wrong["median-from-10th-value"]]
        == abs(mean_weighted - at_position(int(students) // 2)),
        "median-from-10th-value does not use the 10th value",
    )
    need(
        len(median_values) == 2,
        "the 10th and 11th values must differ for these two errors to be distinct",
    )
    need(
        options[wrong["tallest-bar-as-median"]] == max(counts) - mean_weighted,
        "tallest-bar-as-median does not use the tallest bar",
    )
    step = item["calculator_path"][0]
    result = bc_calc_expr.compile_expr(step["expr"])(0.0)
    need(
        abs(result - float(mean_weighted)) < 1e-9 and Fraction(str(step["reads"])) == mean_weighted,
        "the calculator path does not read the mean",
    )
    return record(
        "exact",
        f"mean {float(mean_weighted):g}, median {float(median_cumulative):g}, difference "
        f"{float(difference):g}",
        ["sorted list of 20 values", "weighted sum and cumulative counts"],
    )


# -- q16: a composite of linear functions ----------------------------------------------------------

Q16_TASK = r"What is the value of \(g(4)+g(10)\)?"
Q16_BINDINGS = [
    bound("stem", r"\(f(x) = <<f_slope>>x - <<f_const>>\)"),
    bound("stem", r"\(g(f(x)) = <<h_slope>>x + <<h_const>>\)"),
    bound("stem", r"\(g(<<input>>)+g(<<input2>>)\)"),
]


def check_q16() -> dict[str, Any]:
    item = load("sat-1-m1-q16")
    f_slope, f_const, h_slope, h_const, target, target2 = inputs(
        item,
        "f_slope",
        "f_const",
        "h_slope",
        "h_const",
        "input",
        "input2",
        task=Q16_TASK,
        bindings=Q16_BINDINGS,
    )
    # Method 1: find the input x that f sends to the target, then evaluate the composite there.
    x = (target + f_const) / f_slope
    x2 = (target2 + f_const) / f_slope
    by_inverse = h_slope * x + h_const + h_slope * x2 + h_const
    # Method 2: write g(u) = a u + b from g(f(x)) = h_slope x + h_const, then evaluate g(target).
    a = h_slope / f_slope
    b = h_const + a * f_const
    by_formula = a * target + b + a * target2 + b
    need(by_inverse == by_formula, f"{by_inverse} and {by_formula} disagree")
    # g is linear, so g(f(x)) = a(f_slope x - f_const) + b must equal the composite for every x.
    need(
        all(a * (f_slope * t - f_const) + b == h_slope * t + h_const for t in range(-5, 6)),
        "g is not consistent with the composite",
    )
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == by_inverse])
    wrong = named_wrong(item)
    sign_slip = (target - f_const) / f_slope  # 3x = -1 for 3x - 5 = 4 read as 3x = 4 - 5
    need(
        options[wrong["sign-slip-solving-inner"]]
        == h_slope * sign_slip + h_const + h_slope * x2 + h_const,
        "sign-slip-solving-inner is not the slipped inverse",
    )
    need(
        options[wrong["omits-first-addend"]] == h_slope * x2 + h_const,
        "omits-first-addend does not report only the second addend",
    )
    need(
        options[wrong["plugs-into-composite"]]
        == h_slope * target + h_slope * target2 + 2 * h_const,
        "plugs-into-composite is not the composite at the input",
    )
    return record(
        "exact",
        f"f(x) = {int(target)} at x = {x}; f(x) = {int(target2)} at x = {x2}; "
        f"requested sum = {by_inverse}",
        ["invert f then evaluate the composite", "write g(u) = au + b and evaluate"],
    )


# -- the rest of module m1 (batch of 17) -----------------------------------------------------------


def option_pair(text: str) -> tuple[Fraction, Fraction]:
    """The ordered pair of an option written as an inline formula holding `(x, y)`."""
    match = re.fullmatch(r"\\\(\((-?\d+), (-?\d+)\)\\\)", text)
    need(match is not None, f"the option {text!r} is not an ordered pair of integers")
    return Fraction(int(match.group(1))), Fraction(int(match.group(2)))


def poly_text(text: str) -> list[Fraction]:
    """Coefficients [x^2, x^1, x^0] of a quadratic written `ax^2 + bx + c` (a, b, c optional),
    with or without the inline-formula delimiters, read term by term."""
    body = text.strip().removeprefix("\\(").removesuffix("\\)").strip()
    out = [Fraction(0)] * 3
    for term in body.replace(" - ", " + -").split(" + "):
        match = re.fullmatch(r"(-?)(\d*)(x\^2|x)?", term.strip())
        need(match is not None and term.strip() != "", f"cannot read the term {term!r}")
        sign, digits, power = match.groups()
        value = Fraction(int(digits) if digits else (1 if power else 0))
        if not digits and not power:
            raise CheckFailure(f"cannot read the term {term!r}")
        out[{"x^2": 0, "x": 1, None: 2}[power]] += -value if sign else value
    return out


def line_text(text: str) -> tuple[Fraction, Fraction]:
    """(slope, intercept) of an option written as the inline formula `y = mx + b`."""
    match = re.fullmatch(r"\\\(y = (-?)(\d*)x ([+-]) (\d+)\\\)", text)
    need(match is not None, f"the option {text!r} is not a line y = mx + b")
    sign, digits, bsign, intercept = match.groups()
    slope = Fraction(int(digits) if digits else 1) * (-1 if sign else 1)
    return slope, Fraction(int(intercept)) * (1 if bsign == "+" else -1)


def fraction_option(text: str) -> Fraction:
    match = re.fullmatch(r"\\\(\\frac\{(\d+)\}\{(\d+)\}\\\)", text)
    need(match is not None, f"the option {text!r} is not a fraction")
    return Fraction(int(match.group(1)), int(match.group(2)))


def calc_reads(item: dict[str, Any], index: int, at: float, want: Fraction) -> None:
    """The calculator step `index` evaluates, at x = `at`, to what it says it reads."""
    step = item["calculator_path"][index]
    result = bc_calc_expr.compile_expr(step["expr"])(at)
    need(
        step["op"] == "evaluate" and abs(result - float(want)) < 1e-9,
        f"calculator step {index + 1} does not read {want}",
    )
    need(
        Fraction(str(step["reads"])) == want,
        f"calculator step {index + 1} says it reads {step['reads']}",
    )


def path_is(item: dict[str, Any], *ops: str) -> None:
    """The calculator path is exactly these operations, in this order."""
    have = tuple(step["op"] for step in item["calculator_path"])
    need(have == ops, f"the calculator path runs {have}, not {ops}")


def path_exprs(item: dict[str, Any], *exprs: str) -> None:
    """Step by step, the calculator path types exactly these expressions: a swap of two plots
    describes the wrong curve in each readout."""
    have = tuple(step["expr"] for step in item["calculator_path"])
    need(have == exprs, f"the calculator path types {have}, not {exprs}")


def reads_say(item: dict[str, Any], index: int, *phrases: str, never: tuple[str, ...] = ()) -> None:
    """What plot step `index` says it shows names every phrase and none of the words in `never`
    (a first plot cannot report a crossing with a curve that is not yet plotted)."""
    text = str(item["calculator_path"][index]["reads"])
    for phrase in phrases:
        # a whole number: "x = 9" is not found in "x = 99", nor "(5, 0)" in "(5, 01)"
        found = re.search(rf"(?<![\d.]){re.escape(phrase)}(?![\d.]*\d)", text)
        need(found is not None, f"calculator step {index + 1} does not say {phrase!r}: {text!r}")
    for word in never:
        need(word not in text, f"calculator step {index + 1} speaks of {word!r} too early")


def key_letter(item: dict[str, Any], options: dict[str, Fraction], value: Fraction) -> None:
    keyed(item, [letter for letter, v in options.items() if v == value])


# -- q01: a linear equation ------------------------------------------------------------------------

Q01_TASK = r"what is the value of \(x\)?"
Q01_BINDINGS = [bound("stem", r"\(<<factor>>(x - <<inner>>) = <<slope>>x + <<constant>>\)")]


def check_q01() -> dict[str, Any]:
    item = load("sat-1-m1-q01")
    factor, inner, slope, constant = inputs(
        item, "factor", "inner", "slope", "constant", task=Q01_TASK, bindings=Q01_BINDINGS
    )
    # Method 1: collect terms, divide.
    by_algebra = (constant + factor * inner) / (factor - slope)
    # Method 2: scan whole numbers and test both sides exactly.
    scan = [Fraction(x) for x in range(-100, 101) if factor * (x - inner) == slope * x + constant]
    need(scan == [by_algebra], f"the scan finds {scan}, the algebra {by_algebra}")
    options = numeric_options(item)
    key_letter(item, options, by_algebra)
    wrong = named_wrong(item)
    den = factor - slope
    expected = {
        "distribution-sign-error": (constant - factor * inner) / den,
        "drops-constant": factor * inner / den,
        "distributes-to-first-term-only": (constant + inner) / den,
    }
    for error, value in expected.items():
        need(options[wrong[error]] == value, f"{error} is not {value}")
    return record(
        "exact",
        f"{int(factor)}(x - {int(inner)}) = {int(slope)}x + {int(constant)}, x = {by_algebra}",
        ["collect terms and divide", "scan of whole numbers, both sides tested"],
    )


# -- q03: a rate with a change of unit -------------------------------------------------------------

Q03_TASK = "how many liters of water does the pump move in 2 hours?"
Q03_BINDINGS = [
    bound("stem", "moves <<liters>> liters of water every <<minutes>> minutes"),
    bound("stem", "in <<hours>> hours"),
    bound("path", "<<liters>>/<<minutes>>*(<<hours>>*60)"),
]


def check_q03() -> dict[str, Any]:
    item = load("sat-1-m1-q03")
    liters, minutes, hours = inputs(
        item, "liters", "minutes", "hours", task=Q03_TASK, bindings=Q03_BINDINGS
    )
    # Method 1: the unit rate per minute, times the minutes.
    by_rate = liters / minutes * (hours * 60)
    # Method 2: the number of whole intervals that fit, times the amount in one interval.
    intervals = hours * 60 / minutes
    need(intervals.denominator == 1, "the time is not a whole number of intervals")
    by_intervals = intervals * liters
    need(by_rate == by_intervals, "the two methods disagree")
    options = numeric_options(item)
    key_letter(item, options, by_rate)
    wrong = named_wrong(item)
    need(options[wrong["rate-times-hours"]] == liters / minutes * hours, "rate-times-hours")
    need(options[wrong["scales-by-hours-only"]] == liters * hours, "scales-by-hours-only")
    need(options[wrong["scales-by-minutes"]] == liters * hours * 60, "scales-by-minutes")
    calc_reads(item, 0, 0.0, by_rate)
    return record(
        "exact",
        f"{int(liters)} L per {int(minutes)} min for {int(hours)} h = {by_rate} L",
        ["unit rate times the minutes", "whole intervals times the amount per interval"],
    )


# -- q04: the area of a polygon with right angles --------------------------------------------------

Q04_TASK = "What is the area, in square units, of the polygon?"
Q04_BINDINGS = [
    bound("figure", "<<bottom>>", "segments.ab.label"),
    bound("figure", "<<right>>", "segments.bc.label"),
    bound("figure", "<<top>>", "segments.ef.label"),
    bound("figure", "<<left>>", "segments.fa.label"),
    bound("figure", "Polygon ABCDEF with four labelled sides", "title"),
    bound("path", "<<bottom>>*<<left>>-(<<bottom>>-<<top>>)*(<<left>>-<<right>>)"),
]


def shoelace(points: list[tuple[Fraction, Fraction]]) -> Fraction:
    total = Fraction(0)
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1], strict=True):
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def check_q04() -> dict[str, Any]:
    item = load("sat-1-m1-q04")
    bottom, right, top, left = inputs(
        item, "bottom", "right", "top", "left", task=Q04_TASK, bindings=Q04_BINDINGS
    )
    spec = spec_of(item)
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    corners = {p["id"]: (Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]}
    ring = [corners[c] for c in "ABCDEF"]
    # The labels are the lengths of the drawn sides (a figure to scale).
    lengths = {
        (s["from"] + s["to"]): abs(corners[s["to"]][0] - corners[s["from"]][0])
        + abs(corners[s["to"]][1] - corners[s["from"]][1])
        for s in spec["segments"]
    }
    need(
        [lengths["AB"], lengths["BC"], lengths["EF"], lengths["FA"]] == [bottom, right, top, left],
        "a labelled side is not the length of the side drawn",
    )
    # Method 1: two rectangles, the lower and the upper.
    by_rectangles = bottom * right + top * (left - right)
    # Method 2: the shoelace formula on the six corners of the drawn polygon.
    by_shoelace = shoelace(ring)
    need(by_rectangles == by_shoelace, f"{by_rectangles} and {by_shoelace} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_rectangles)
    wrong = named_wrong(item)
    perimeter = sum(lengths.values(), Fraction(0))
    need(
        options[wrong["perimeter-for-area"]] == perimeter, "perimeter-for-area is not the perimeter"
    )
    need(options[wrong["ignores-missing-corner"]] == bottom * left, "ignores-missing-corner")
    corner = (bottom - top) * (left - right)
    need(options[wrong["adds-corner-instead-of-removing"]] == bottom * left + corner, "adds-corner")
    calc_reads(item, 0, 0.0, by_rectangles)
    return record(
        "exact",
        f"{int(bottom)} x {int(left)} less the {int(bottom - top)} x {int(left - right)} corner = "
        f"{by_rectangles}",
        ["two rectangles", "shoelace formula on the drawn corners"],
    )


# -- q05: a linear model read from a graph ---------------------------------------------------------

Q05_TASK = "How many gallons of water are in the rain barrel 11 hours after the storm begins?"
Q05_BINDINGS = [
    bound("figure", "<<rate>>*x+<<start>>", "curves.f.expr"),
    bound("figure", "Water in barrel", "curves.f.label"),
    bound("stem", "<<hours>> hours after the storm begins"),
]


def check_q05() -> dict[str, Any]:
    item = load("sat-1-m1-q05")
    rate, start, hours = inputs(
        item, "rate", "start", "hours", task=Q05_TASK, bindings=Q05_BINDINGS
    )
    spec = spec_of(item)
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    marked = [(Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]]
    (x1, y1), (x2, y2) = marked[0], marked[1]
    # Method 1: the rise over the run between the two marked points, then the starting value.
    slope = (y2 - y1) / (x2 - x1)
    intercept = y1 - slope * x1
    by_points = slope * hours + intercept
    need(
        (slope, intercept) == (rate, start),
        f"the marked points give y = {slope}x + {intercept}, not the params' line",
    )
    # Method 2: the figure's own expression, evaluated by the calculator's parser at 11.
    curve = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    need(all(curve(float(x)) == float(y) for x, y in marked), "the curve misses a marked point")
    by_curve = Fraction(str(round(curve(float(hours)), 9)))
    need(by_points == by_curve, f"{by_points} and {by_curve} disagree")
    key = entry_checks(item, [by_points])
    wrong = named_wrong(item)
    need(lib.parse(wrong["omits-starting-amount"]) == rate * hours, "omits-starting-amount")
    need(lib.parse(wrong["adds-hours-and-starting-amount"]) == hours + start, "adds-hours")
    need(lib.parse(wrong["starting-amount-as-rate"]) == start * hours, "starting-amount-as-rate")
    return record(
        "exact",
        f"y = {int(rate)}x + {int(start)} from (0, {int(start)}) and (4, {int(y2)}), "
        f"y({int(hours)}) = {key[0]}",
        ["slope and intercept from the two marked points", "the figure's expression evaluated"],
        key,
    )


# -- q07: a line from its slope and a point --------------------------------------------------------

Q07_TASK = "Which of the following is an equation of the line?"
Q07_BINDINGS = [bound("stem", r"\(<<slope>>\)"), bound("stem", r"\((<<px>>, <<py>>)\)")]


def check_q07() -> dict[str, Any]:
    item = load("sat-1-m1-q07")
    slope, px, py = inputs(item, "slope", "px", "py", task=Q07_TASK, bindings=Q07_BINDINGS)
    # Method 1: the intercept from the point, written in point-slope form.
    intercept = py - slope * px
    by_form = [
        letter for letter, text in item["options"].items() if line_text(text) == (slope, intercept)
    ]
    keyed(item, by_form)
    # Method 2: each option must pass through the point and through a second point one step on.
    through = [
        letter
        for letter, text in item["options"].items()
        if (lambda m, b: m * px + b == py and m * (px + 1) + b == py + slope)(*line_text(text))
    ]
    keyed(item, through)
    wrong = named_wrong(item)
    expected = {
        "point-x-sign-error": (slope, slope * px + py),  # y - py = m(x + px)
        "y-coordinate-as-intercept": (slope, py),
        "slope-sign-error": (-slope, py + slope * px),  # y - py = -m(x - px)
    }
    for error, line in expected.items():
        need(line_text(item["options"][wrong[error]]) == line, f"{error} is not {line}")
    return record(
        "exact",
        f"y = {int(slope)}x + {int(intercept)} through ({int(px)}, {int(py)})",
        [
            "intercept from the point, point-slope form",
            "each option through the point and a second point",
        ],
    )


# -- q08: a line and a parabola --------------------------------------------------------------------

Q08_TASK = r"what is the value of \(y\) for that solution?"
Q08_BINDINGS = [
    bound("stem", r"\(y = x^<<power>> - <<const>>\)"),
    bound("stem", r"\(y = <<slope>>x\)"),
    bound("stem", r"\(x > <<bound>>\)"),
    bound("path", "x^<<power>>-<<const>>"),
    bound("path", "<<slope>>*x"),
]


def check_q08() -> dict[str, Any]:
    item = load("sat-1-m1-q08")
    const, slope, power, low = inputs(
        item, "const", "slope", "power", "bound", task=Q08_TASK, bindings=Q08_BINDINGS
    )
    need(power == 2, "this check reads a parabola")
    # Method 1: x^2 - slope x - const = 0, roots from the exact square root of the discriminant.
    root = _exact_sqrt(slope * slope + 4 * const)
    roots = sorted([(slope + root) / 2, (slope - root) / 2])
    chosen = [x for x in roots if x > low]
    need(len(chosen) == 1, f"{chosen} meet the condition x > {low}")
    by_roots = slope * chosen[0]
    # Method 2: scan whole x, keeping the intersections of the two curves.
    hits = [Fraction(x) for x in range(-60, 61) if x * x - const == slope * x]
    need(hits == roots, f"the scan finds {hits}, the formula {roots}")
    by_scan = [slope * x for x in hits if x > low]
    need(by_scan == [by_roots], "the two methods disagree")
    options = numeric_options(item)
    key_letter(item, options, by_roots)
    wrong = named_wrong(item)
    need(options[wrong["other-solutions-y-value"]] == slope * roots[0], "other-solutions-y-value")
    need(options[wrong["other-solutions-x-value"]] == roots[0], "other-solutions-x-value")
    need(options[wrong["x-value-for-y-value"]] == chosen[0], "x-value-for-y-value")
    # The calculator's two curves cross at the chosen point.
    parabola = bc_calc_expr.compile_expr(item["calculator_path"][0]["expr"])
    straight = bc_calc_expr.compile_expr(item["calculator_path"][1]["expr"])
    need(
        abs(parabola(float(chosen[0])) - straight(float(chosen[0]))) < 1e-9
        and abs(straight(float(chosen[0])) - float(by_roots)) < 1e-9,
        "the plotted curves do not cross at the key",
    )
    # The first plot shows the parabola alone; the crossings are reported after the second plot.
    path_is(item, "plot", "plot")
    path_exprs(item, f"x^{int(power)}-{int(const)}", f"{int(slope)}*x")
    reads_say(item, 0, f"({int(low)}, {-int(const)})", never=("line", "cross", "intersect"))
    # the default window stops at y = 10, so the readout says to extend it to the key's y
    reads_say(item, 1, "two points", f"y reaches {by_roots}", f"({chosen[0]}, {by_roots})")
    return record(
        "exact",
        f"x^2 - {int(const)} = {int(slope)}x at x = {chosen[0]}, y = {by_roots}",
        ["quadratic formula, exact root", "scan of whole x for the intersections"],
    )


# -- q10: two kinds of ticket ----------------------------------------------------------------------

Q10_TASK = "How many student tickets did the playhouse sell?"
Q10_BINDINGS = [
    bound("stem", "sold <<total>> tickets to a Saturday show"),
    bound("stem", "Adult tickets cost <<adult_price>> dollars each"),
    bound("stem", "student tickets cost <<student_price>> dollars each"),
    bound("stem", "collected <<revenue>> dollars from ticket sales"),
]


def check_q10() -> dict[str, Any]:
    item = load("sat-1-m1-q10")
    total, adult_price, student_price, revenue = inputs(
        item,
        "total",
        "adult_price",
        "student_price",
        "revenue",
        task=Q10_TASK,
        bindings=Q10_BINDINGS,
    )
    # Method 1: eliminate the number of adult tickets.
    by_elimination = (adult_price * total - revenue) / (adult_price - student_price)
    # Method 2: try every split of the tickets and keep the one that collects the revenue.
    splits = [
        Fraction(s)
        for s in range(int(total) + 1)
        if adult_price * (total - s) + student_price * s == revenue
    ]
    need(splits == [by_elimination], f"the splits {splits} and elimination {by_elimination} differ")
    options = numeric_options(item)
    key_letter(item, options, by_elimination)
    wrong = named_wrong(item)
    need(options[wrong["reports-adult-count"]] == total - by_elimination, "reports-adult-count")
    need(options[wrong["assumes-equal-split"]] == total / 2, "assumes-equal-split")
    need(options[wrong["revenue-over-student-price"]] == revenue / student_price, "revenue-over")
    return record(
        "exact",
        f"a + s = {int(total)}, {int(adult_price)}a + {int(student_price)}s = {int(revenue)}, "
        f"s = {by_elimination}",
        ["elimination of the adult count", "every split of the tickets tried"],
    )


# -- q11: a product less a binomial ----------------------------------------------------------------

Q11_TASK = r"Which of the following expressions is equivalent to \((2x - 3)(x + 4) - (x^2 - 5)\)?"
Q11_BINDINGS = [
    bound("stem", r"\((<<lead>>x - <<const1>>)(x + <<const2>>) - (x^<<power>> - <<const3>>)\)")
]


def check_q11() -> dict[str, Any]:
    item = load("sat-1-m1-q11")
    lead, c1, c2, power, c3 = inputs(
        item, "lead", "const1", "const2", "power", "const3", task=Q11_TASK, bindings=Q11_BINDINGS
    )
    need(power == 2, "this check reads a quadratic")
    # Method 1: coefficients of the product, then of the difference.
    product = [lead, lead * c2 - c1, -c1 * c2]
    by_coefficients = [product[0] - 1, product[1], product[2] + c3]
    by_option = [
        letter for letter, text in item["options"].items() if poly_text(text) == by_coefficients
    ]
    keyed(item, by_option)

    # Method 2: the expression itself evaluated at seven whole numbers against each option.
    def original(x: Fraction) -> Fraction:
        return (lead * x - c1) * (x + c2) - (x**2 - c3)

    agreeing = [
        letter
        for letter, text in item["options"].items()
        if all(
            sum(c * Fraction(x) ** (2 - i) for i, c in enumerate(poly_text(text)))
            == original(Fraction(x))
            for x in range(-3, 4)
        )
    ]
    keyed(item, agreeing)
    wrong = named_wrong(item)
    expected = {
        "subtracts-only-first-term": [product[0] - 1, product[1], product[2] - c3],
        "cross-term-sign-error": [product[0] - 1, lead * c2 + c1, product[2] + c3],
        "adds-instead-of-subtracts": [product[0] + 1, product[1], product[2] - c3],
    }
    for error, coefficients in expected.items():
        need(
            poly_text(item["options"][wrong[error]]) == coefficients,
            f"{error} is not {coefficients}",
        )
    return record(
        "exact",
        f"x^2 + {int(by_coefficients[1])}x - {int(-by_coefficients[2])}",
        ["coefficients of the product and the difference", "values at seven whole numbers"],
    )


# -- q12: the angles of an isosceles triangle ------------------------------------------------------

Q12_TASK = r"What is the measure, in degrees, of angle \(A\)?"
Q12_BINDINGS = [
    bound("stem", r"\(<<b_coef>>x + <<b_const>>\)"),
    bound("stem", r"\(<<a_coef>>x + <<a_const>>\)"),
]


def check_q12() -> dict[str, Any]:
    item = load("sat-1-m1-q12")
    b_coef, b_const, a_coef, a_const = inputs(
        item, "b_coef", "b_const", "a_coef", "a_const", task=Q12_TASK, bindings=Q12_BINDINGS
    )
    # Method 1: 2(b x + b') + a x + a' = 180, solved for x.
    x = (180 - 2 * b_const - a_const) / (2 * b_coef + a_coef)
    by_algebra = a_coef * x + a_const
    # Method 2: try every whole x and keep those that make three positive angles add to 180.
    angles = [
        a_coef * Fraction(t) + a_const
        for t in range(1, 91)
        if 2 * (b_coef * t + b_const) + a_coef * t + a_const == 180
        and min(b_coef * t + b_const, a_coef * t + a_const) > 0
    ]
    need(angles == [by_algebra], f"the scan finds {angles}, the algebra {by_algebra}")
    key = entry_checks(item, [by_algebra])
    wrong = named_wrong(item)
    need(lib.parse(wrong["reports-base-angle"]) == b_coef * x + b_const, "reports-base-angle")
    need(lib.parse(wrong["reports-x"]) == x, "reports-x")
    need(lib.parse(wrong["reports-sum-of-base-angles"]) == 2 * (b_coef * x + b_const), "sum")
    return record(
        "exact",
        f"x = {x}, angle A = {key[0]}, angles B and C = {b_coef * x + b_const}",
        ["angle sum solved for x", "every whole x tried against the angle sum"],
        key,
    )


# -- q13: a pair that satisfies two inequalities ---------------------------------------------------

Q13_TASK = (
    r"Which of the following ordered pairs \((x, y)\) is a solution to the system of inequalities "
    r"\(y > 2x - 3\) and \(y \le -x + 6\)?"
)
Q13_BINDINGS = [
    bound("stem", r"\(y > <<m1>>x - <<b1>>\)"),
    bound("stem", r"\(y \le -x + <<b2>>\)"),
]


def check_q13() -> dict[str, Any]:
    item = load("sat-1-m1-q13")
    m1, b1, b2 = inputs(item, "m1", "b1", "b2", task=Q13_TASK, bindings=Q13_BINDINGS)
    pairs = {letter: option_pair(text) for letter, text in item["options"].items()}

    def first(x: Fraction, y: Fraction) -> bool:
        return y > m1 * x - b1

    def second(x: Fraction, y: Fraction) -> bool:
        return y <= -x + b2

    # Method 1: substitute each pair in both inequalities.
    by_substitution = [k for k, (x, y) in pairs.items() if first(x, y) and second(x, y)]
    keyed(item, by_substitution)
    # Method 2: a lattice built from the inequalities solved for x, not by testing them. For each
    # whole y, x < (y + b1) / m1 gives x <= (y + b1 - 1) // m1 and x <= b2 - y: take every whole x
    # up to the smaller bound.
    lattice = {
        (Fraction(x), Fraction(y))
        for y in range(-10, 11)
        for x in range(-10, int(min((y + b1 - 1) // m1, b2 - y)) + 1)
    }
    keyed(item, [k for k, pair in pairs.items() if pair in lattice])
    wrong = named_wrong(item)
    a = pairs[wrong["checks-only-first-inequality"]]
    need(first(*a) and not second(*a), "checks-only-first-inequality: must pass the first only")
    b = pairs[wrong["strict-inequality-read-as-inclusive"]]
    need(b[1] == m1 * b[0] - b1 and second(*b), "strict-inequality: must lie on the first boundary")
    need(b not in lattice, "the strict boundary point must not be in the lattice")
    d = pairs[wrong["checks-only-second-inequality"]]
    need(second(*d) and not first(*d) and d[1] != m1 * d[0] - b1, "checks-only-second")
    return record(
        "exact",
        f"({int(pairs[item['key']][0])}, {int(pairs[item['key']][1])}) meets y > {int(m1)}x - "
        f"{int(b1)} and y <= -x + {int(b2)}",
        [
            "each pair substituted in both inequalities",
            "whole x up to the bounds solved for x at each whole y",
        ],
    )


# -- q15: the minimum of a quadratic ---------------------------------------------------------------

Q15_TASK = r"What is the minimum value of \(f\)?"
Q15_BINDINGS = [bound("stem", r"\(f(x) = <<lead>>x^<<power>> - <<linear>>x + <<const>>\)")]


def check_q15() -> dict[str, Any]:
    item = load("sat-1-m1-q15")
    lead, power, linear, const = inputs(
        item, "lead", "power", "linear", "const", task=Q15_TASK, bindings=Q15_BINDINGS
    )
    need(power == 2 and lead > 0, "this check reads an upward parabola")
    # Method 1: the vertex from -b / 2a, then the function there.
    vertex = linear / (2 * lead)
    by_vertex = lead * vertex**2 - linear * vertex + const
    # Method 2: completing the square gives the height of the vertex directly, and a scan of whole
    # numbers finds no lower value.
    by_square = const - linear**2 / (4 * lead)
    scan = min(lead * Fraction(x) ** 2 - linear * x + const for x in range(-30, 31))
    need(by_vertex == by_square == scan, f"{by_vertex}, {by_square} and {scan} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_vertex)
    wrong = named_wrong(item)
    need(
        options[wrong["subtracts-the-constant"]] == lead * vertex**2 - linear * vertex - const,
        "subtracts-the-constant",
    )
    need(options[wrong["vertex-x-for-minimum"]] == vertex, "vertex-x-for-minimum")
    need(options[wrong["y-intercept-for-minimum"]] == const, "y-intercept-for-minimum")
    return record(
        "exact",
        f"vertex x = {vertex}, f({vertex}) = {by_vertex}",
        ["vertex formula and evaluation", "completed square and a scan of whole numbers"],
    )


# -- q17: a radical equation with an extraneous root -----------------------------------------------

Q17_TASK = r"What is the solution to the equation \(\sqrt{x - 5} = x - 7\)?"
Q17_BINDINGS = [
    bound("stem", r"\(\sqrt{x - <<radicand>>} = x - <<shift>>\)"),
    bound("path", "sqrt(x-<<radicand>>)"),
    bound("path", "x-<<shift>>"),
]


def check_q17() -> dict[str, Any]:
    item = load("sat-1-m1-q17")
    radicand, shift = inputs(item, "radicand", "shift", task=Q17_TASK, bindings=Q17_BINDINGS)
    # Method 1: square both sides, solve the quadratic and test each root in the original equation
    # (the square root of a perfect square is exact).
    b, c = 2 * shift + 1, shift * shift + radicand
    root = _exact_sqrt(b * b - 4 * c)
    candidates = sorted([(b + root) / 2, (b - root) / 2])
    valid = [x for x in candidates if x >= radicand and _exact_sqrt(x - radicand) == x - shift]
    need(len(valid) == 1 and len(candidates) == 2, f"valid roots {valid} of {candidates}")
    # Method 2: write x = radicand + k^2 for k >= 0 and look for k = x - shift.
    scan = [radicand + k * k for k in range(0, 200) if radicand + k * k - shift == k]
    need([Fraction(x) for x in scan] == valid, f"the scan finds {scan}, the squaring {valid}")
    key = entry_checks(item, valid)
    wrong = named_wrong(item)
    extraneous = [x for x in candidates if x not in valid][0]
    need(lib.parse(wrong["keeps-extraneous-root"]) == extraneous, "keeps-extraneous-root")
    need(lib.parse(wrong["sum-of-roots"]) == b, "sum-of-roots")
    need(lib.parse(wrong["product-of-roots"]) == c, "product-of-roots")
    curve = bc_calc_expr.compile_expr(item["calculator_path"][0]["expr"])
    straight = bc_calc_expr.compile_expr(item["calculator_path"][1]["expr"])
    need(
        abs(curve(float(valid[0])) - straight(float(valid[0]))) < 1e-9
        and abs(curve(float(extraneous)) - straight(float(extraneous))) > 0.5,
        "the plotted curves must meet at the key and not at the extraneous root",
    )
    path_is(item, "plot", "plot")
    path_exprs(item, f"sqrt(x-{int(radicand)})", f"x-{int(shift)}")
    reads_say(item, 0, f"({int(radicand)}, 0)")
    reads_say(item, 1, "once", f"x = {valid[0]}")
    return record(
        "exact",
        f"x - {int(radicand)} = (x - {int(shift)})^2 gives {int(candidates[0])} and "
        f"{int(candidates[1])}; only {key[0]} works",
        ["square, solve, test each root", "x = 5 + k^2 scan for k = x - 7"],
        key,
    )


# -- q18: the x-intercept of a perpendicular line --------------------------------------------------

Q18_TASK = r"What is the \(x\)-coordinate of the point where line \(q\) crosses the \(x\)-axis?"
Q18_BINDINGS = [
    bound("stem", r"\(<<p_x>>x + <<p_y>>y = <<p_c>>\)"),
    bound("stem", r"\((<<qx>>, <<qy>>)\)"),
]


def check_q18() -> dict[str, Any]:
    item = load("sat-1-m1-q18")
    a, b, _c, qx, qy = inputs(
        item, "p_x", "p_y", "p_c", "qx", "qy", task=Q18_TASK, bindings=Q18_BINDINGS
    )
    # Method 1: slope of p is -a/b, so q has slope b/a; then the point-slope form at y = 0.
    slope_q = b / a
    by_slope = qx - qy / slope_q
    # Method 2: q runs along the normal vector (a, b) of p, through (qx, qy): (qx + a t, qy + b t).
    t = -qy / b
    by_normal = qx + a * t
    need(by_slope == by_normal, f"{by_slope} and {by_normal} disagree")
    key = entry_checks(item, [by_slope])
    wrong = named_wrong(item)
    need(lib.parse(wrong["sign-slip-at-the-axis"]) == qx + qy / slope_q, "sign-slip-at-the-axis")
    need(lib.parse(wrong["reports-y-intercept"]) == qy - slope_q * qx, "reports-y-intercept")
    need(lib.parse(wrong["parallel-slope"]) == qx + qy * b / a, "parallel-slope")
    return record(
        "exact",
        f"slope of q {slope_q}, y = 0 at x = {key[0]}",
        ["perpendicular slope and point-slope form", "parametric line along the normal vector"],
        key,
    )


# -- q19: a sine in a right triangle (geometry figure) ---------------------------------------------

Q19_TASK = r"What is the sine of angle \(ABD\)?"
Q19_BINDINGS = [
    bound("figure", "<<ad>>", "segments.ad.label"),
    bound("figure", "<<dc>>", "segments.dc.label"),
    bound("figure", "Right triangle ABC with segment BD to side AC", "title"),
]


def check_q19() -> dict[str, Any]:
    item = load("sat-1-m1-q19")
    ad, dc = inputs(item, "ad", "dc", task=Q19_TASK, bindings=Q19_BINDINGS)
    spec = spec_of(item)
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    pts = {p["id"]: (Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]}
    # Method 1: AB^2 = AD * AC from the altitude, then opposite over hypotenuse.
    ab = _exact_sqrt(ad * (ad + dc))
    by_similarity = ad / ab
    # Method 2: from the drawn coordinates, sin = |cross| / (|BA| |BD|) at B.
    (bx, by), (ax, ay), (dx, dy) = pts["B"], pts["A"], pts["D"]
    ux, uy, vx, vy = ax - bx, ay - by, dx - bx, dy - by
    lengths = _exact_sqrt(ux * ux + uy * uy) * _exact_sqrt(vx * vx + vy * vy)
    by_coordinates = abs(ux * vy - uy * vx) / lengths
    need(by_similarity == by_coordinates, f"{by_similarity} and {by_coordinates} disagree")
    # The figure is what the stem says: right angles at B and at D, and the labelled lengths.
    cx, cy = pts["C"]
    need((ax - bx) * (cx - bx) + (ay - by) * (cy - by) == 0, "angle ABC is not a right angle")
    need((ax - dx) * (bx - dx) + (ay - dy) * (by - dy) == 0, "BD is not perpendicular to AC")
    need((dx - ax, cx - dx) == (ad, dc) and ay == dy == cy == 0, "AD and DC are not the labels")
    options = {k: fraction_option(v) for k, v in item["options"].items()}
    need(list(options.values()) == sorted(options.values()), "the options are not in order")
    keyed(item, [k for k, v in options.items() if v == by_similarity])
    bd = _exact_sqrt(vx * vx + vy * vy)
    wrong = named_wrong(item)
    need(options[wrong["tangent-for-sine"]] == ad / bd, "tangent-for-sine")
    need(options[wrong["cosine-for-sine"]] == bd / ab, "cosine-for-sine")
    need(options[wrong["ratio-inverted"]] == bd / ad, "ratio-inverted")
    return record(
        "exact",
        f"AB = {ab}, BD = {bd}, sine of angle ABD = {by_similarity}",
        [
            "altitude to the hypotenuse and opposite over hypotenuse",
            "cross product at B from the drawn points",
        ],
    )


# -- q20: the least squares line of a scatterplot --------------------------------------------------

Q20_TASK = "Which of the following is the equation of the least squares line for the data"
Q20_NAMES = ["weeks"] + [f"x{i}" for i in range(1, 9)] + [f"y{i}" for i in range(1, 9)]
Q20_BINDINGS = [
    bound("stem", "each of <<weeks>> weeks"),
    bound("figure", "Height of a sunflower seedling by week", "title"),
    bound("figure", "Week", "x_label"),
    bound("figure", "Height (cm)", "y_label"),
    bound("figure", "<<x1>>, <<x2>>, <<x3>>, <<x4>>, <<x5>>, <<x6>>, <<x7>>, <<x8>>", "points.x"),
    bound("figure", "<<y1>>, <<y2>>, <<y3>>, <<y4>>, <<y5>>, <<y6>>, <<y7>>, <<y8>>", "points.y"),
    bound("path", "(<<y1>>+<<y2>>+<<y3>>+<<y4>>+<<y5>>+<<y6>>+<<y7>>+<<y8>>)/<<weeks>>"),
]


def through(points: list[tuple[Fraction, Fraction]]) -> tuple[Fraction, Fraction]:
    (x1, y1), (x2, y2) = points
    slope = (y2 - y1) / (x2 - x1)
    return slope, y1 - slope * x1


def check_q20() -> dict[str, Any]:
    item = load("sat-1-m1-q20")
    values = inputs(item, *Q20_NAMES, task=Q20_TASK, bindings=Q20_BINDINGS)
    weeks, xs, ys = values[0], values[1:9], values[9:17]
    spec = spec_of(item)
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    plotted = [(Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]]
    data = list(zip(xs, ys, strict=True))
    need(plotted == data and len(data) == weeks, "the plotted points are not the params")
    n = Fraction(len(data))
    # Method 1: slope = Sxy / Sxx about the means, intercept through the point of means.
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in data)
    sxx = sum((x - mean_x) ** 2 for x in xs)
    by_means = (sxy / sxx, mean_y - sxy / sxx * mean_x)
    # Method 2: the two normal equations solved by Cramer's rule.
    sx, sy = sum(xs), sum(ys)
    sxy2, sx2 = sum(x * y for x, y in data), sum(x * x for x in xs)
    det = n * sx2 - sx * sx
    by_normal = ((n * sxy2 - sx * sy) / det, (sy * sx2 - sx * sxy2) / det)
    need(by_means == by_normal, f"{by_means} and {by_normal} disagree")
    options = {k: line_text(v) for k, v in item["options"].items()}
    keyed(item, [k for k, line in options.items() if line == by_means])
    # The key is the only option through the point of means (the path's second step).
    keyed(item, [k for k, (m, b) in options.items() if m * mean_x + b == mean_y])
    wrong = named_wrong(item)
    expected = {
        "line-through-middle-points": through([data[3], data[4]]),
        "line-through-first-and-last-points": through([data[0], data[7]]),
        "line-through-first-two-points": through([data[0], data[1]]),
    }
    for error, line in expected.items():
        need(options[wrong[error]] == line, f"{error} is not {line}")
    calc_reads(item, 0, 0.0, mean_y)
    slope, intercept = by_means
    slope_step, intercept_step, centroid_step = item["calculator_path"][1:]
    need(slope_step["expr"] == "(8*1044-36*204)/(8*204-36^2)", "the fit slope formula changed")
    calc_reads(item, 1, 0.0, slope)
    need(intercept_step["expr"] == "204/8-3*(36/8)", "the intercept formula changed")
    calc_reads(item, 2, 0.0, intercept)
    need(
        centroid_step["expr"] == f"{int(slope)}*{float(mean_x):g}+{int(intercept)}",
        "centroid check changed",
    )
    calc_reads(item, 3, 0.0, mean_y)
    path_is(item, "evaluate", "evaluate", "evaluate", "evaluate")
    return record(
        "exact",
        f"y = {slope}x + {intercept} through the means ({mean_x}, {mean_y})",
        ["Sxy over Sxx about the means", "normal equations by Cramer's rule"],
    )


# -- q21: a difference of two rational expressions -------------------------------------------------

Q21_TASK = (
    r"Which of the following expressions is equivalent to "
    r"\(\frac{3}{x - 2} - \frac{2}{x + 1}\), for \(x > 2\)?"
)
Q21_BINDINGS = [
    bound("stem", r"\(\frac{<<n1>>}{x - <<d1>>} - \frac{<<n2>>}{x + <<d2>>}\)"),
    bound("stem", r"\(x > <<bound>>\)"),
]
Q21_OPTION = re.compile(r"\\\(\\frac\{([^{}]+)\}\{\(x - 2\)\(x \+ 1\)\}\\\)")


def linear_text(text: str) -> tuple[Fraction, Fraction]:
    """(a, b) of a numerator written `ax + b`, `x - b`, `ax - b` or a constant."""
    match = re.fullmatch(r"(?:(-?)(\d*)x(?: ([+-]) (\d+))?|(-?\d+))", text.strip())
    need(match is not None, f"cannot read the numerator {text!r}")
    sign, digits, bsign, constant, whole = match.groups()
    if whole is not None:
        return Fraction(0), Fraction(int(whole))
    slope = Fraction(int(digits) if digits else 1) * (-1 if sign else 1)
    intercept = Fraction(int(constant)) * (1 if bsign == "+" else -1) if constant else Fraction(0)
    return slope, intercept


def check_q21() -> dict[str, Any]:
    item = load("sat-1-m1-q21")
    n1, d1, n2, d2, low = inputs(
        item, "n1", "d1", "n2", "d2", "bound", task=Q21_TASK, bindings=Q21_BINDINGS
    )
    numerators = {}
    for letter, text in item["options"].items():
        match = Q21_OPTION.fullmatch(text)
        need(match is not None, f"the option {text!r} is not over (x - 2)(x + 1)")
        numerators[letter] = linear_text(match.group(1))
    need(d1 == 2 and d2 == 1, "the options share the denominator of the original")
    # Method 1: the numerator of the combined fraction, coefficient by coefficient.
    combined = (n1 - n2, n1 * d2 + n2 * d1)
    keyed(item, [k for k, v in numerators.items() if v == combined])

    # Method 2: exact values of the original and of each option at nine points beyond the bound.
    def original(x: Fraction) -> Fraction:
        return n1 / (x - d1) - n2 / (x + d2)

    agreeing = [
        k
        for k, (a, b) in numerators.items()
        if all(
            (a * x + b) / ((x - d1) * (x + d2)) == original(x)
            for x in (low + Fraction(j, 2) for j in range(1, 10))
        )
    ]
    keyed(item, agreeing)
    wrong = named_wrong(item)
    expected = {
        "sign-slip-distributing-minus": (n1 - n2, n1 * d2 - n2 * d1),
        "subtracts-numerators-only": (Fraction(0), n1 - n2),
        "adds-instead-of-subtracts": (n1 + n2, n1 * d2 - n2 * d1),
    }
    for error, numerator in expected.items():
        need(numerators[wrong[error]] == numerator, f"{error} is not {numerator}")
    return record(
        "exact",
        f"numerator {'' if combined[0] == 1 else int(combined[0])}x + {int(combined[1])} over "
        "(x - 2)(x + 1)",
        ["numerator coefficients over the common denominator", "exact values at nine points"],
    )


# -- q22: constants that make a system dependent ---------------------------------------------------

Q22_TASK = r"what is the value of \(k + c\)?"
Q22_BINDINGS = [
    bound("stem", r"\(<<a>>x - <<b>>y = <<c1>>\)"),
    bound("stem", r"\(kx + <<d>>y = c\)"),
]


def check_q22() -> dict[str, Any]:
    item = load("sat-1-m1-q22")
    a, b, c1, d = inputs(item, "a", "b", "c1", "d", task=Q22_TASK, bindings=Q22_BINDINGS)
    # Method 1: scale the first equation so that its y-coefficient is d.
    scale = d / -b
    k, c = a * scale, c1 * scale
    by_scaling = k + c
    # Method 2: the determinant must vanish, and the second equation must hold at two points of the
    # first line.
    k2 = -(a * d) / b
    points = [(c1 / a, Fraction(0)), (Fraction(0), -c1 / b)]
    c2 = {k2 * x + d * y for x, y in points}
    need(len(c2) == 1 and k2 == k, "the second equation is not the first, scaled")
    by_determinant = k2 + c2.pop()
    need(by_scaling == by_determinant, f"{by_scaling} and {by_determinant} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_scaling)
    wrong = named_wrong(item)
    need(options[wrong["sign-error-on-k"]] == -k + c, "sign-error-on-k")
    need(options[wrong["sign-error-on-c"]] == k - c, "sign-error-on-c")
    need(options[wrong["wrong-sign-multiplier"]] == -k - c, "wrong-sign-multiplier")
    return record(
        "exact",
        f"k = {k}, c = {c}, k + c = {by_scaling}",
        [
            "first equation scaled to the y-coefficient",
            "determinant zero and two points of the line",
        ],
    )


# -- module m2-lower (22 items) --------------------------------------------------------------------
#
# The easier second-stage Math module. Every key is recomputed by two methods that share no code and
# every named wrong value or option is reproduced from the same params, as for module m1.


def fraction_text(text: str) -> Fraction:
    """A number written as an inline formula: an integer, a decimal or a fraction, with a sign."""
    match = re.fullmatch(r"\\\((-?)(?:(\d+(?:\.\d+)?)|\\frac\{(\d+)\}\{(\d+)\})\\\)", text)
    need(match is not None, f"the option {text!r} is not a number or a fraction")
    sign, whole, top, bottom = match.groups()
    value = Fraction(whole) if whole is not None else Fraction(int(top), int(bottom))
    return -value if sign else value


def inequality_text(text: str, variable: str) -> tuple[str, Fraction]:
    """(symbol, bound) of an option written `\\(v > n\\)`, `\\(v < n\\)` or `\\(v \\ge n\\)` in the
    variable the question asks about; an inequality in another letter is refused."""
    match = re.fullmatch(rf"\\\({re.escape(variable)} (>|<|\\ge) (-?\d+)\\\)", text)
    need(match is not None, f"the option {text!r} is not an inequality in {variable}")
    symbol = {">": ">", "<": "<", "\\ge": ">="}[match.group(1)]
    return symbol, Fraction(int(match.group(2)))


def holds(symbol: str, value: Fraction, bound: Fraction) -> bool:
    return {">": value > bound, "<": value < bound, ">=": value >= bound}[symbol]


def reads_match(item: dict[str, Any], index: int, at: float, claimed: Fraction) -> bool:
    """Whether calculator step `index`, an evaluation at `at`, truly reads `claimed` and says so."""
    step = item["calculator_path"][index]
    result = bc_calc_expr.compile_expr(step["expr"])(at)
    return (
        step["op"] == "evaluate"
        and abs(result - float(claimed)) < 1e-9
        and Fraction(str(step["reads"])) == claimed
    )


def readout_is_held(
    item: dict[str, Any], index: int, want: Fraction, wrong: list[Fraction] | None = None
) -> None:
    """The readout of an evaluation step is the true value, and a nearby or a distractor value is
    refused as a readout of the same step."""
    need(reads_match(item, index, 0.0, want), f"calculator step {index + 1} does not read {want}")
    refused = [want + 1, want - 1, *(wrong or [])]
    need(
        not any(reads_match(item, index, 0.0, w) for w in refused if w != want),
        f"calculator step {index + 1} would accept a wrong readout",
    )


def reads_numbers(step: dict[str, Any]) -> list[Fraction]:
    return [Fraction(t) for t in re.findall(r"-?\d+(?:\.\d+)?", step["reads"])]


def read_back(item: dict[str, Any]) -> dict[str, Any]:
    spec = spec_of(item)
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    return spec


# -- m2-lower q01: an exponential function from its graph ------------------------------------------

L01_TASK = r"Which of the following equations defines \(f\)?"
L01_BINDINGS = [
    bound("figure", "<<start>>*<<base>>^x", "curves.f.expr"),
    bound("figure", "y = f(x)", "curves.f.label"),
]
L01_EXPONENTIAL = re.compile(r"\\\(f\(x\) = (\d+)\((\d+)\)\^x\\\)")
L01_LINE = re.compile(r"\\\(f\(x\) = (\d+)x \+ (\d+)\\\)")
L01_SQUARE = re.compile(r"\\\(f\(x\) = (\d+)x\^2 \+ (\d+)\\\)")


def check_l01() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q01")
    start, base = inputs(item, "start", "base", task=L01_TASK, bindings=L01_BINDINGS)
    spec = read_back(item)
    need(spec["curves"][0]["expr"] == f"{start}*{base}^x", "the figure's curve is not the params'")
    marked = [(Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]]
    # Method 1: the marked values have a constant ratio and start at the y-intercept, so the
    # equation is a(b)^x with a and b read from them; an option is the key only if it has that form.
    ordered = sorted(marked)
    ratios = {ordered[i + 1][1] / ordered[i][1] for i in range(len(ordered) - 1)}
    need(len(ratios) == 1 and ordered[0][0] == 0, "the marked points are not a growth sequence")
    ratio = ratios.pop()
    forms = {k: L01_EXPONENTIAL.fullmatch(t) for k, t in item["options"].items()}
    by_ratio = [
        k
        for k, m in forms.items()
        if m is not None
        and (Fraction(int(m.group(1))), Fraction(int(m.group(2)))) == (ordered[0][1], ratio)
    ]
    keyed(item, by_ratio)

    # Method 2: every option, and the figure's own curve, evaluated at each marked point.
    def function(text: str) -> Any:
        body = text.removeprefix(r"\(f(x) = ").removesuffix(r"\)")
        return bc_calc_expr.compile_expr(re.sub(r"(\d)([x(])", r"\1*\2", body))

    curve = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    need(all(abs(curve(float(x)) - float(y)) < 1e-9 for x, y in marked), "the curve misses a point")

    def through(letter: str) -> list[bool]:
        f = function(item["options"][letter])
        return [abs(f(float(x)) - float(y)) < 1e-9 for x, y in ordered]

    keyed(item, [k for k in item["options"] if all(through(k))])
    wrong = named_wrong(item)
    need(
        item["options"][wrong["swaps-initial-value-and-base"]]
        == rf"\(f(x) = {int(base)}({int(start)})^x\)",
        "swaps-initial-value-and-base is not the swapped form",
    )
    # The line and the squared option are each rebuilt from the params: both start at (0, start)
    # and pass through (1, start * base), so each has the coefficient start * (base - 1); neither
    # reaches the third marked value.
    third = start * base**2
    rise = start * (base - 1)
    line = L01_LINE.fullmatch(item["options"][wrong["linear-through-first-two-points"]])
    need(line is not None, "linear-through-first-two-points is not a line of the form ax + b")
    need(
        (Fraction(line.group(1)), Fraction(line.group(2))) == (rise, start),
        "the line is not the one through the first two marked points",
    )
    need(start + 2 * rise == 9 and start + 2 * rise != third, "the line's third value is not 9")
    square = L01_SQUARE.fullmatch(item["options"][wrong["power-function-for-exponential"]])
    need(square is not None, "power-function-for-exponential is not of the form ax^2 + b")
    need(
        (Fraction(square.group(1)), Fraction(square.group(2))) == (rise, start),
        "the squared option is not the one through the first two marked points",
    )
    need(
        rise * 2**2 + start == 15 and rise * 2**2 + start != third,
        "the squared option's third value is not 15",
    )
    for error in ("linear-through-first-two-points", "power-function-for-exponential"):
        flags = through(wrong[error])
        need(flags == [True, True, False], f"{error} is not right at the first two points only")
    return record(
        "structural",
        f"f(x) = {int(start)}({int(ratio)})^x from (0, {int(ordered[0][1])}), "
        f"(1, {int(ordered[1][1])}), (2, {int(ordered[2][1])})",
        ["constant ratio of the marked values", "options evaluated at the marked points"],
    )


# -- m2-lower q02: a linear equation with a fraction -----------------------------------------------

L02_TASK = r"What value of \(x\) satisfies the equation \(\frac{3x}{5} + 4 = 13\)?"
L02_BINDINGS = [bound("stem", r"\(\frac{<<a>>x}{<<b>>} + <<c>> = <<d>>\)")]


def check_l02() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q02")
    a, b, c, d = inputs(item, "a", "b", "c", "d", task=L02_TASK, bindings=L02_BINDINGS)
    # Method 1: undo the constant, then the fraction, in reverse order.
    by_inverse = (d - c) * b / a
    # Method 2: substitute every option, and every integer in a range, into the equation.
    options = numeric_options(item)
    solutions = [Fraction(x) for x in range(-200, 201) if a * x / b + c == d]
    need(solutions == [by_inverse], f"the scan finds {solutions}")
    keyed(item, [k for k, v in options.items() if a * v / b + c == d])
    wrong = named_wrong(item)
    need(options[wrong["stops-before-isolating-x"]] == d - c, "stops-before-isolating-x")
    need(options[wrong["multiplies-by-numerator"]] == (d - c) * a, "multiplies-by-numerator")
    need(options[wrong["divides-by-coefficient-only"]] == (d - c) / a, "divides-by-coefficient")
    return record(
        "exact",
        f"{int(a)}x/{int(b)} + {int(c)} = {int(d)}, x = {by_inverse}",
        ["inverse operations in reverse order", "each option and an integer scan substituted"],
    )


# -- m2-lower q03: the area of a trapezoid ---------------------------------------------------------

L03_TASK = "What is the area, in square feet, of the flower bed?"
L03_BINDINGS = [
    bound("figure", "<<bottom>>", "segments.ab.label"),
    bound("figure", "<<top>>", "segments.cd.label"),
    bound("figure", "<<height>>", "segments.da.label"),
    bound("figure", "Flower bed ABCD with height AD", "title"),
    bound("path", "(<<top>>+<<bottom>>)/2*<<height>>"),
]


def check_l03() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q03")
    bottom, top, height = inputs(
        item, "bottom", "top", "height", task=L03_TASK, bindings=L03_BINDINGS
    )
    spec = read_back(item)
    drawn = {p["id"]: (Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]}
    need(
        drawn
        == {
            "A": (Fraction(0), Fraction(0)),
            "B": (bottom, Fraction(0)),
            "C": (top, height),
            "D": (Fraction(0), height),
        },
        "the drawn trapezoid is not the one the params give",
    )
    need(
        {(a["at"], a["from"], a["to"]) for a in spec["angles"] if a.get("right")}
        == {("A", "B", "D"), ("D", "A", "C")},
        "the right angles are not at A and D",
    )
    # Method 1: the average of the parallel sides times the height.
    by_formula = (top + bottom) / 2 * height
    # Method 2: the shoelace formula on the drawn corners A, B, C, D.
    by_shoelace = shoelace([drawn["A"], drawn["B"], drawn["C"], drawn["D"]])
    need(by_formula == by_shoelace, f"{by_formula} and {by_shoelace} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_formula)
    wrong = named_wrong(item)
    need(options[wrong["adds-the-parallel-sides-only"]] == top + bottom, "adds-the-parallel-sides")
    need(options[wrong["short-base-times-height"]] == top * height, "short-base-times-height")
    need(options[wrong["long-base-times-height"]] == bottom * height, "long-base-times-height")
    readout_is_held(
        item,
        0,
        by_formula,
        [top + bottom, top * height, bottom * height],
    )
    return record(
        "exact",
        f"(({int(top)} + {int(bottom)}) / 2) x {int(height)} = {by_formula}",
        ["average of the parallel sides times the height", "shoelace formula on the drawn corners"],
    )


# -- m2-lower q04: a probability from a bar graph --------------------------------------------------

L04_TASK = (
    "What is the probability that the member chosen belongs to the brass section "
    "or the percussion section?"
)
L04_BINDINGS = [
    bound("figure", "Orchestra members by section", "title"),
    bound("figure", "Section", "x_label"),
    bound("figure", "Number of members", "y_label"),
    bound("figure", "Strings, Woodwinds, Brass, Percussion", "categories"),
    bound("figure", "Members", "series.members.label"),
    bound(
        "figure",
        "<<strings>>, <<woodwinds>>, <<brass>>, <<percussion>>",
        "series.members.values",
    ),
]


def check_l04() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q04")
    strings, woodwinds, brass, percussion = inputs(
        item, "strings", "woodwinds", "brass", "percussion", task=L04_TASK, bindings=L04_BINDINGS
    )
    spec = read_back(item)
    need(
        spec["categories"] == ["Strings", "Woodwinds", "Brass", "Percussion"]
        and [Fraction(v) for v in spec["series"][0]["values"]]
        == [strings, woodwinds, brass, percussion],
        "the bars are not the params",
    )
    total = strings + woodwinds + brass + percussion
    # Method 1: favourable members over all members.
    by_count = (brass + percussion) / total
    # Method 2: one minus the probability of the opposite event, and a list of every member.
    by_complement = 1 - (strings + woodwinds) / total
    members = (
        ["s"] * int(strings) + ["w"] * int(woodwinds) + ["b"] * int(brass) + ["p"] * int(percussion)
    )
    by_list = Fraction(sum(1 for m in members if m in "bp"), len(members))
    need(by_count == by_complement == by_list, "the three routes disagree")
    key = entry_checks(item, [by_count])
    wrong = named_wrong(item)
    need(lib.parse(wrong["brass-only"]) == brass / total, "brass-only")
    need(lib.parse(wrong["count-for-probability"]) == brass + percussion, "count-for-probability")
    need(
        lib.parse(wrong["complement-of-the-event"]) == (strings + woodwinds) / total,
        "complement-of-the-event",
    )
    return record(
        "exact",
        f"({int(brass)} + {int(percussion)}) / {int(total)} = {by_count}",
        [
            "favourable count over the total",
            "complement of the opposite event and a list of members",
        ],
        key,
    )


# -- m2-lower q05: the time a dropped stone is at a height -----------------------------------------

L05_TASK = "After how many seconds is the stone 10 meters above the river?"
L05_BINDINGS = [
    bound("stem", r"\(h(t) = <<height>> - <<coef>>t^<<power>>\)"),
    bound("stem", "<<target>> meters above the river"),
]


def check_l05() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q05")
    height, coef, power, target = inputs(
        item, "height", "coef", "power", "target", task=L05_TASK, bindings=L05_BINDINGS
    )
    need(power == 2, "this check reads a squared term")
    # Method 1: isolate t^2 and take the exact positive root.
    squared = (height - target) / coef
    by_root = _exact_sqrt(squared)
    # Method 2: the model evaluated at each whole second, and at each option.
    scan = [Fraction(t) for t in range(0, 101) if height - coef * t * t == target]
    need(scan == [by_root], f"the scan finds {scan}")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if height - coef * v * v == target])
    wrong = named_wrong(item)
    need(options[wrong["reports-t-squared"]] == squared, "reports-t-squared")
    need(options[wrong["reports-the-drop-in-height"]] == height - target, "reports-the-drop")
    need(options[wrong["reports-the-target-height"]] == target, "reports-the-target-height")
    return record(
        "exact",
        f"{int(height)} - {int(coef)}t^2 = {int(target)}, t = {by_root}",
        ["isolate t^2 and take the positive root", "model evaluated at each whole second"],
    )


# -- m2-lower q06: when a decreasing line reaches zero ---------------------------------------------

L06_TASK = "How many hours after the hiker starts will the hiker reach the lookout?"
L06_BINDINGS = [
    bound("figure", "<<start>>-<<rate>>*x", "curves.f.expr"),
    bound("figure", "Distance remaining", "curves.f.label"),
]


def check_l06() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q06")
    start, rate = inputs(item, "start", "rate", task=L06_TASK, bindings=L06_BINDINGS)
    spec = read_back(item)
    need(spec["curves"][0]["expr"] == f"{start}-{rate}*x", "the curve is not the params'")
    marked = [(Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]]
    (x1, y1), (x2, y2) = marked
    # Method 1: slope and intercept from the two marked points, then the zero.
    slope = (y2 - y1) / (x2 - x1)
    intercept = y1 - slope * x1
    by_points = -intercept / slope
    # Method 2: the figure's own expression scanned on a quarter-hour grid for its zero.
    curve = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    zeros = [Fraction(n, 4) for n in range(0, 81) if abs(curve(n / 4)) < 1e-9]
    need(zeros == [by_points], f"the scan finds {zeros}")
    key = entry_checks(item, [by_points])
    wrong = named_wrong(item)
    end = Fraction(str(spec["curves"][0]["domain"][1]))
    need(lib.parse(wrong["reads-end-of-drawn-line"]) == end, "reads-end-of-drawn-line")
    need(lib.parse(wrong["reports-the-speed"]) == rate, "reports-the-speed")
    need(
        lib.parse(wrong["reports-the-starting-distance"]) == start, "reports-the-starting-distance"
    )
    return record(
        "exact",
        f"d = {int(intercept)} - {int(-slope)}t, d = 0 at t = {by_points}",
        [
            "slope and intercept from the two marked points",
            "the figure's expression scanned for its zero",
        ],
        key,
    )


# -- m2-lower q07: the sum of two intersection x-coordinates ---------------------------------------

DEFAULT_WINDOW_TOP = Fraction(10)  # the calculator opens on y from -10 to 10 (plot/viewport.ts)
L07_TASK = r"What is the sum of the \(x\)-coordinates of these two points?"
L07_BINDINGS = [
    bound("stem", r"\(y = x^<<power>> - x - <<const>>\)"),
    bound("stem", r"\(y = <<slope>>x + <<intercept>>\)"),
    bound("path", "x^<<power>>-x-<<const>>"),
    bound("path", "<<slope>>*x+<<intercept>>"),
]


def check_l07() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q07")
    power, const, slope, intercept = inputs(
        item, "power", "const", "slope", "intercept", task=L07_TASK, bindings=L07_BINDINGS
    )
    need(power == 2, "this check reads a parabola")
    # Method 1: x^2 - (1 + slope)x - (const + intercept) = 0, so the roots add to 1 + slope.
    by_vieta = 1 + slope
    # Method 2: every whole x where the two expressions agree, and their sum.
    meets = [Fraction(x) for x in range(-100, 101) if x * x - x - const == slope * x + intercept]
    need(len(meets) == 2, f"the scan finds {meets}")
    need(sum(meets) == by_vieta, f"{sum(meets)} and {by_vieta} disagree")
    key = entry_checks(item, [by_vieta])
    wrong = named_wrong(item)
    low, high = meets
    need(lib.parse(wrong["difference-instead-of-sum"]) == high - low, "difference-instead-of-sum")
    need(lib.parse(wrong["product-instead-of-sum"]) == low * high, "product-instead-of-sum")
    ys = sum(slope * x + intercept for x in meets)
    need(lib.parse(wrong["sums-the-y-coordinates"]) == ys, "sums-the-y-coordinates")
    first, second = item["calculator_path"]
    need(
        first["op"] == second["op"] == "plot"
        and first["expr"] == f"x^{int(power)}-x-{int(const)}"
        and second["expr"] == f"{int(slope)}*x+{int(intercept)}",
        "the calculator path does not plot the two expressions of the stem, parabola first",
    )
    # The first readout comes before the line is plotted, so it claims only what the parabola
    # alone shows (that it opens upward and where its lowest point is), and the intersections are
    # read after the second plot.
    need(
        re.fullmatch(
            r"the parabola opens upward, with its lowest point at x = (-?\d+(?:\.\d+)?)",
            first["reads"],
        )
        is not None,
        f"the first readout does not say the parabola opens upward with its lowest point at x: "
        f"{first['reads']!r}",
    )
    need(reads_numbers(first) == [Fraction(1, 2)], "the first readout is not the vertex")
    # The default window stops at y = 10, below the crossing (5, 16), so the second readout first
    # extends the window; the new top is read apart from the x-coordinates of the crossings.
    pattern = re.fullmatch(
        r"with the window extended so y reaches (\d+), the line meets the parabola at two points, "
        r"with x-coordinates (-?\d+) and (-?\d+)",
        second["reads"],
    )
    need(
        pattern is not None,
        f"the second readout does not extend the window and name the x-coordinates: "
        f"{second['reads']!r}",
    )
    top, *named = (Fraction(g) for g in pattern.groups())
    highest = max(x * x - x - const for x in meets)
    need(
        top >= highest > DEFAULT_WINDOW_TOP,
        f"the window top {top} does not reach the crossing at y = {highest}",
    )
    claimed = sorted(named)
    need(claimed == sorted(meets), f"the second readout names {claimed}, not {sorted(meets)}")

    def parabola(x: Fraction) -> Fraction:
        return x * x - x - const

    def line(x: Fraction) -> Fraction:
        return slope * x + intercept

    need(all(parabola(x) == line(x) for x in claimed), "a claimed point is not an intersection")
    need(
        not any(parabola(x + 1) == line(x + 1) or parabola(x - 1) == line(x - 1) for x in claimed),
        "a shifted x-coordinate would still be read as an intersection",
    )
    return record(
        "exact",
        f"x^2 - 3x - 10 = 0, x = {int(low)} and {int(high)}, sum {by_vieta}",
        ["sum of the roots of the quadratic", "scan of whole x where the expressions agree"],
        key,
    )


# -- m2-lower q08: the y-intercept of a line in standard form --------------------------------------

L08_TASK = r"What is the value of \(b\)?"
L08_BINDINGS = [
    bound("stem", r"\(<<a>>x + <<b>>y = <<c>>\)"),
    bound("stem", r"\((<<zero>>, b)\)"),
]


def check_l08() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q08")
    a, b, c, zero = inputs(item, "a", "b", "c", "zero", task=L08_TASK, bindings=L08_BINDINGS)
    need(zero == 0, "the point is on the y-axis")
    # Method 1: set x = 0 in the equation and solve for y.
    by_substitution = (c - a * zero) / b
    # Method 2: two other points of the line, found by choosing x = b and x = 2b, and the line
    # through them carried back to x = 0.
    first = (b, (c - a * b) / b)
    second = (2 * b, (c - a * 2 * b) / b)
    slope = (second[1] - first[1]) / (second[0] - first[0])
    intercept = first[1] - slope * first[0]
    need(slope == -a / b, f"the slope through the two points is {slope}")
    need(by_substitution == intercept, f"{by_substitution} and {intercept} disagree")
    options = numeric_options(item)
    key_letter(item, options, intercept)
    wrong = named_wrong(item)
    need(options[wrong["coefficient-as-intercept"]] == b, "coefficient-as-intercept")
    need(options[wrong["x-intercept-for-y-intercept"]] == c / a, "x-intercept-for-y-intercept")
    need(options[wrong["constant-as-intercept"]] == c, "constant-as-intercept")
    return record(
        "exact",
        f"{int(a)}(0) + {int(b)}b = {int(c)}, b = {by_substitution}",
        ["x set to 0 in the equation", "line through two other points carried back to x = 0"],
    )


# -- m2-lower q09: corresponding angles of parallel lines ------------------------------------------

L09_TASK = r"What is the measure, in degrees, of the angle formed with line \(m\)?"
L09_BINDINGS = [
    bound("stem", r"\(<<a>>x + <<b>>\)"),
    bound("stem", r"\(<<c>>x + <<d>>\)"),
]


def check_l09() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q09")
    a, b, c, d = inputs(item, "a", "b", "c", "d", task=L09_TASK, bindings=L09_BINDINGS)
    # Method 1: equal corresponding angles, solved for x.
    x = (d - b) / (a - c)
    by_solving = a * x + b
    # Method 2: every whole x from 0 to 90 whose two angles agree and fit in a straight line.
    scan = [Fraction(v) for v in range(0, 91) if a * v + b == c * v + d and 0 < a * v + b < 180]
    need(scan == [x], f"the scan finds {scan}")
    by_scan = a * scan[0] + b
    need(by_solving == by_scan, "the angle differs between the routes")
    options = numeric_options(item)
    key_letter(item, options, by_solving)
    wrong = named_wrong(item)
    need(options[wrong["reports-x-for-angle"]] == x, "reports-x-for-angle")
    need(options[wrong["omits-constant-term"]] == a * x, "omits-constant-term")
    need(options[wrong["reports-the-adjacent-angle"]] == 180 - by_solving, "adjacent angle")
    return record(
        "exact",
        f"{int(a)}x + {int(b)} = {int(c)}x + {int(d)}, x = {x}, angle {by_solving}",
        ["equal angles solved for x", "scan of whole x with both angles equal"],
    )


# -- m2-lower q10: factoring a quadratic -----------------------------------------------------------

L10_TASK = r"Which of the following is equivalent to \(x^2 - 5x - 24\)?"
L10_BINDINGS = [bound("stem", r"\(x^<<power>> - <<b>>x - <<c>>\)")]
L10_OPTION = re.compile(r"\\\(\(x ([+-]) (\d+)\)\(x ([+-]) (\d+)\)\\\)")


def shifts(text: str) -> tuple[int, int]:
    match = L10_OPTION.fullmatch(text)
    need(match is not None, f"the option {text!r} is not a product of two binomials")
    s1, n1, s2, n2 = match.groups()
    return (int(n1) if s1 == "+" else -int(n1), int(n2) if s2 == "+" else -int(n2))


def check_l10() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q10")
    power, b, c = inputs(item, "power", "b", "c", task=L10_TASK, bindings=L10_BINDINGS)
    need(power == 2, "this check reads a quadratic")
    # Method 1: the integer pair with product -c and sum -b.
    pairs = {
        tuple(sorted((p, q)))
        for p in range(-60, 61)
        for q in range(-60, 61)
        if p * q == -c and p + q == -b
    }
    need(len(pairs) == 1, f"the pairs are {pairs}")
    wanted = pairs.pop()
    parsed = {k: shifts(t) for k, t in item["options"].items()}
    keyed(item, [k for k, s in parsed.items() if tuple(sorted(s)) == wanted])
    # Method 2: expand every option and compare it with the quadratic at nine points.
    matching = [
        k
        for k, (p, q) in parsed.items()
        if all((x + p) * (x + q) == x * x - b * x - c for x in range(-4, 5))
    ]
    keyed(item, matching)
    wrong = named_wrong(item)
    p, q = wanted
    need(
        parsed[wrong["signs-of-both-factors-reversed"]] == (-p, -q)
        or parsed[wrong["signs-of-both-factors-reversed"]] == (-q, -p),
        "signs reversed",
    )
    other = parsed[wrong["factor-pair-with-wrong-difference"]]
    need(
        other[0] * other[1] == -c and other[0] + other[1] != -b, "factor-pair-with-wrong-difference"
    )
    both = parsed[wrong["both-factors-negative"]]
    need(
        both[0] + both[1] == -(abs(p) + abs(q)) and both[0] * both[1] == c, "both-factors-negative"
    )
    return record(
        "exact",
        f"x^2 - {int(b)}x - {int(c)} = (x {'+' if p >= 0 else '-'} {abs(p)})"
        f"(x {'+' if q >= 0 else '-'} {abs(q)})",
        [
            "integer pair with the right sum and product",
            "options expanded and compared at nine points",
        ],
    )


# -- m2-lower q11: the price of one muffin ---------------------------------------------------------

L11_TASK = "What is the price, in dollars, of one muffin?"
L11_BINDINGS = [
    bound("stem", "<<t1>> dollars for <<m1>> muffins and <<s1>> scones"),
    bound("stem", "<<t2>> dollars for <<m2>> muffins and <<s2>> scones"),
]


def check_l11() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q11")
    t1, m1, s1, t2, m2, s2 = inputs(
        item, "t1", "m1", "s1", "t2", "m2", "s2", task=L11_TASK, bindings=L11_BINDINGS
    )
    # Method 1: Cramer's rule.
    det = m1 * s2 - m2 * s1
    muffin = (t1 * s2 - t2 * s1) / det
    scone = (m1 * t2 - m2 * t1) / det
    # Method 2: every pair of prices on the quarter-dollar grid up to 10 dollars.
    grid = [Fraction(n, 4) for n in range(1, 41)]
    both = [(m, s) for m in grid for s in grid if m1 * m + s1 * s == t1 and m2 * m + s2 * s == t2]
    need(both == [(muffin, scone)], f"the grid finds {both}")
    key = entry_checks(item, [muffin])
    wrong = named_wrong(item)
    need(lib.parse(wrong["price-of-the-other-item"]) == scone, "price-of-the-other-item")
    need(lib.parse(wrong["sum-of-both-prices"]) == muffin + scone, "sum-of-both-prices")
    need(
        lib.parse(wrong["ignores-the-scones"]) == t1 / m1,
        "ignores-the-scones",
    )
    return record(
        "exact",
        f"muffin {muffin}, scone {scone}",
        ["Cramer's rule", "every pair of quarter-dollar prices tried"],
        key,
    )


# -- m2-lower q12: what a margin of error supports -------------------------------------------------

L12_TASK = (
    "Which of the following is the most appropriate conclusion about the population mean of "
    "riders’ "
    "reported typical trip times, using the full margin of error?"
)
L12_BINDINGS = [
    bound("stem", "<<n>> riders"),
    bound("stem", "<<mean>> minutes"),
    bound("stem", "<<margin>> minutes at a <<conf>>% confidence level"),
    bound("path", "<<mean>>-<<margin>>"),
    bound("path", "<<mean>>+<<margin>>"),
]
L12_INTERVAL = re.compile(
    r"The population mean of riders’ reported typical trip times plausibly lies from "
    r"(\d+) to (\d+) minutes\."
)
L12_EXACT = re.compile(
    r"The population mean of riders’ reported typical trip times is exactly (\d+) minutes\."
)
L12_EACH = re.compile(
    r"Every rider's reported typical trip time plausibly lies from (\d+) to (\d+) minutes\."
)


def reading(text: str) -> tuple[str, Fraction, Fraction]:
    """(what the statement is about, low, high); an exact value has low equal to high."""
    for kind, form in (("mean-interval", L12_INTERVAL), ("individuals", L12_EACH)):
        match = form.fullmatch(text)
        if match:
            return kind, Fraction(int(match.group(1))), Fraction(int(match.group(2)))
    match = L12_EXACT.fullmatch(text)
    need(match is not None, f"cannot read the statement {text!r}")
    return "mean-exact", Fraction(int(match.group(1))), Fraction(int(match.group(1)))


def check_l12() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q12")
    n, mean, margin, conf = inputs(
        item, "n", "mean", "margin", "conf", task=L12_TASK, bindings=L12_BINDINGS
    )
    readings = {k: reading(t) for k, t in item["options"].items()}
    # Method 1: the interval from the sample mean plus and minus the margin, about the mean.
    low, high = mean - margin, mean + margin
    keyed(item, [k for k, r in readings.items() if r == ("mean-interval", low, high)])
    # Method 2: the interval is centred on the sample mean with half-width equal to the margin, and
    # it is a statement about the mean and not about individuals.
    keyed(
        item,
        [
            k
            for k, (kind, lo, hi) in readings.items()
            if kind == "mean-interval" and (lo + hi) / 2 == mean and (hi - lo) / 2 == margin
        ],
    )
    wrong = named_wrong(item)
    need(readings[wrong["unwarranted-certainty"]] == ("mean-exact", mean, mean), "certainty")
    need(readings[wrong["interval-for-individuals"]] == ("individuals", low, high), "individuals")
    need(readings[wrong["lower-half-only"]] == ("mean-interval", low, mean), "lower half only")
    need(0 < conf < 100 and n > 0, "the sample size and confidence level are sensible")
    readout_is_held(item, 0, low, [mean, high])
    readout_is_held(item, 1, high, [mean, low])
    return record(
        "exact",
        f"{int(mean)} +- {int(margin)} gives {int(low)} to {int(high)} for the mean",
        ["sample mean plus and minus the margin", "centre and half-width of each stated interval"],
    )


# -- m2-lower q13: the percent decrease of an exponential function ---------------------------------

L13_TASK = r"Which of the following statements about \(f\) is true?"
L13_BINDINGS = [bound("stem", r"\(f(t) = <<start>>(<<factor>>)^t\)")]
L13_OPTION = re.compile(
    r"The value of \\\(f\(t\)\\\) decreases by ([\d,.]+)(%)? "
    r"for each 1-unit increase in \\\(t\\\)\."
)


def check_l13() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q13")
    start, factor = inputs(item, "start", "factor", task=L13_TASK, bindings=L13_BINDINGS)
    claims: dict[str, tuple[Fraction, bool]] = {}
    for letter, text in item["options"].items():
        match = L13_OPTION.fullmatch(text)
        need(match is not None, f"cannot read the statement {text!r}")
        claims[letter] = (Fraction(match.group(1).replace(",", "")), match.group(2) is not None)

    def value(t: int) -> Fraction:
        return start * factor**t

    # Method 1: the ratio of successive values is the factor, so the percent decrease is 100 less
    # 100 times the factor.
    need({value(t + 1) / value(t) for t in range(10)} == {factor}, "the ratio is not constant")
    percent = 100 - 100 * factor
    keyed(
        item, [k for k, (amount, is_percent) in claims.items() if is_percent and amount == percent]
    )
    # Method 2: the drop in each of ten successive units, as an amount and as a percent.
    drops = [value(t) - value(t + 1) for t in range(10)]
    need(len(set(drops)) == 10, "the drops are not all different")
    percents = {drop / value(t) * 100 for t, drop in enumerate(drops)}
    need(len(percents) == 1, "the percent drop is not constant")

    def true_for_every_unit(amount: Fraction, is_percent: bool) -> bool:
        if is_percent:
            return all(drop / value(t) * 100 == amount for t, drop in enumerate(drops))
        return all(drop == amount for drop in drops)

    keyed(item, [k for k, (a, p) in claims.items() if true_for_every_unit(a, p)])
    wrong = named_wrong(item)
    need(claims[wrong["remaining-percent-as-decrease"]] == (100 * factor, True), "remaining")
    need(claims[wrong["constant-drop-for-exponential"]] == (drops[0], False), "constant drop")
    need(claims[wrong["multiplier-as-percent"]] == (factor, True), "multiplier as percent")
    return record(
        "exact",
        f"multiplier {factor}, a {percent}% decrease each unit",
        ["ratio of successive values", "drop of each of ten successive units"],
    )


# -- m2-lower q14: a tangent in a right triangle ---------------------------------------------------

L14_TASK = r"What is the value of \(\tan A\)?"
L14_BINDINGS = [
    bound("figure", "<<hyp>>", "segments.ab.label"),
    bound("figure", "<<leg>>", "segments.bc.label"),
    bound("figure", "Right triangle ABC", "title"),
]


def check_l14() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q14")
    hyp, leg = inputs(item, "hyp", "leg", task=L14_TASK, bindings=L14_BINDINGS)
    spec = read_back(item)
    other = _exact_sqrt(hyp * hyp - leg * leg)
    drawn = {p["id"]: (Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]}
    need(
        drawn
        == {"A": (other, Fraction(0)), "B": (Fraction(0), leg), "C": (Fraction(0), Fraction(0))},
        "the drawn triangle is not the one the params give",
    )
    # Method 1: the missing leg by the Pythagorean theorem, then opposite over adjacent.
    by_sides = leg / other
    # Method 2: the angle at A from the drawn points, as |cross| over dot of the two arms.
    ax, ay = drawn["A"]
    arm_c = (drawn["C"][0] - ax, drawn["C"][1] - ay)
    arm_b = (drawn["B"][0] - ax, drawn["B"][1] - ay)
    cross = arm_c[0] * arm_b[1] - arm_c[1] * arm_b[0]
    dot = arm_c[0] * arm_b[0] + arm_c[1] * arm_b[1]
    by_points = abs(cross) / dot
    need(by_sides == by_points, f"{by_sides} and {by_points} disagree")
    options = {k: fraction_option(t) for k, t in item["options"].items()}
    key_letter(item, options, by_sides)
    wrong = named_wrong(item)
    need(options[wrong["sine-for-tangent"]] == leg / hyp, "sine-for-tangent")
    need(options[wrong["cosine-for-tangent"]] == other / hyp, "cosine-for-tangent")
    need(options[wrong["ratio-inverted"]] == other / leg, "ratio-inverted")
    return record(
        "exact",
        f"AC = {other}, tan A = {by_sides}",
        [
            "Pythagorean theorem and opposite over adjacent",
            "cross over dot product at A on the drawn points",
        ],
    )


# -- m2-lower q15: a linear inequality with a negative factor --------------------------------------

L15_TASK = r"Which of the following is the solution set of the inequality \(-3(2x - 4) > 18\)?"
L15_BINDINGS = [bound("stem", r"\(-<<k>>(<<a>>x - <<b>>) > <<c>>\)")]


def check_l15() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q15")
    k, a, b, c = inputs(item, "k", "a", "b", "c", task=L15_TASK, bindings=L15_BINDINGS)
    options = {letter: inequality_text(t, "x") for letter, t in item["options"].items()}
    # Method 1: distribute, divide by the negative coefficient and reverse the symbol.
    bound_value = (c - k * b) / (-k * a)
    keyed(item, [letter for letter, s in options.items() if s == ("<", bound_value)])
    # Method 2: the original inequality and each option tested on a half-integer grid.
    grid = [Fraction(n, 2) for n in range(-40, 41)]
    truth = [-k * (a * x - b) > c for x in grid]
    keyed(
        item,
        [
            letter
            for letter, (symbol, edge) in options.items()
            if [holds(symbol, x, edge) for x in grid] == truth
        ],
    )
    wrong = named_wrong(item)
    slipped = (c + k * b) / (-k * a)
    need(options[wrong["does-not-reverse-the-inequality"]] == (">", bound_value), "no reversal")
    need(options[wrong["sign-error-when-distributing"]] == ("<", slipped), "sign error")
    need(
        options[wrong["sign-error-and-no-reversal"]] == (">", slipped), "sign error and no reversal"
    )
    return record(
        "exact",
        f"-6x + 12 > 18, x < {bound_value}",
        ["distribute, divide by a negative and reverse", "inequality and options tested on a grid"],
    )


# -- m2-lower q16: a solution of a quadratic equation ----------------------------------------------

L16_TASK = r"Which of the following is a solution to the equation \(2x^2 - 5x = 12\)?"
L16_BINDINGS = [
    bound("stem", r"\(<<lead>>x^<<power>> - <<b>>x = <<c>>\)"),
    bound("path", "<<lead>>*x^<<power>>-<<b>>*x-<<c>>"),
]


def check_l16() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q16")
    lead, power, b, c = inputs(
        item, "lead", "power", "b", "c", task=L16_TASK, bindings=L16_BINDINGS
    )
    need(power == 2, "this check reads a quadratic")
    options = {k: fraction_text(t) for k, t in item["options"].items()}
    # Method 1: the quadratic formula with an exact root of the discriminant.
    root = _exact_sqrt(b * b + 4 * lead * c)
    roots = {(b + root) / (2 * lead), (b - root) / (2 * lead)}
    keyed(item, [k for k, v in options.items() if v in roots])
    # Method 2: every rational p/q with p dividing c and q dividing the leading coefficient.
    divisors_c = [d for d in range(1, int(c) + 1) if c % d == 0]
    divisors_a = [d for d in range(1, int(lead) + 1) if lead % d == 0]
    candidates = {s * Fraction(p, q) for p in divisors_c for q in divisors_a for s in (1, -1)}
    found = {v for v in candidates if lead * v**2 - b * v == c}
    need(found == roots, f"the rational root scan finds {found}")
    keyed(item, [k for k, v in options.items() if lead * v**2 - b * v == c])
    wrong = named_wrong(item)
    big = max(roots)
    need(options[wrong["reports-the-product-of-the-solutions"]] == -c / lead, "product")
    need(options[wrong["negates-the-solution"]] == -big, "negates-the-solution")
    need(options[wrong["reports-the-vertex-x-coordinate"]] == b / (2 * lead), "vertex")
    step = item["calculator_path"][0]
    need(
        step["op"] == "plot" and step["expr"] == f"{int(lead)}*x^{int(power)}-{int(b)}*x-{int(c)}",
        "the calculator path does not plot the equation moved to one side",
    )
    plotted = bc_calc_expr.compile_expr(step["expr"])
    # The numbers are only half of the readout: they must be the x-values where the curve crosses
    # the x-axis (a crossing of the y-axis, or a point read from the wrong axis, is another claim).
    says = re.fullmatch(
        r"the parabola crosses the x-axis at x = (-?\d+(?:\.\d+)?) and x = (-?\d+(?:\.\d+)?)",
        step["reads"],
    )
    need(says is not None, f"the readout does not name the x-axis crossings: {step['reads']!r}")
    claimed = sorted(reads_numbers(step))
    need(claimed == sorted(roots), f"the readout names {claimed}, not {sorted(roots)}")
    need(all(abs(plotted(float(r))) < 1e-9 for r in claimed), "the plotted curve misses a root")
    need(
        not any(abs(plotted(float(r) + 1)) < 1e-9 for r in claimed),
        "a shifted point would still be read as a root",
    )
    return record(
        "exact",
        f"solutions {sorted(str(r) for r in roots)}",
        ["quadratic formula, exact root", "rational root candidates substituted"],
    )


# -- m2-lower q17: the constant that gives infinitely many solutions -------------------------------

L17_TASK = r"For which value of \(c\) does the equation have infinitely many solutions?"
L17_BINDINGS = [bound("stem", r"\(<<m>>(x - <<k>>) + <<j>> = <<m>>x + c\)")]


def check_l17() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q17")
    m, k, j = inputs(item, "m", "k", "j", task=L17_TASK, bindings=L17_BINDINGS)
    # Method 1: the left side is mx - mk + j, so the sides agree for every x when c = j - mk.
    by_coefficients = j - m * k
    # Method 2: each option tested at eleven values of x; it is an identity only if every one holds.
    options = numeric_options(item)
    keyed(
        item,
        [
            letter
            for letter, c in options.items()
            if all(m * (x - k) + j == m * x + c for x in range(-5, 6))
        ],
    )
    key_letter(item, options, by_coefficients)
    wrong = named_wrong(item)
    need(options[wrong["sign-error-on-the-constant"]] == -by_coefficients, "sign error")
    need(options[wrong["omits-the-added-constant"]] == -m * k, "omits-the-added-constant")
    need(
        options[wrong["subtracts-the-added-constant"]] == -m * k - j, "subtracts-the-added-constant"
    )
    return record(
        "exact",
        f"{int(m)}x - {int(m * k - j)} = {int(m)}x + c, c = {by_coefficients}",
        ["constants matched after simplifying", "each option tested at eleven values of x"],
    )


# -- m2-lower q18: the constants of a completed square ---------------------------------------------

L18_TASK = r"What is the value of \(h + k\)?"
L18_BINDINGS = [
    bound("stem", r"\(x^<<power>> - <<b>>x + <<c>>\)"),
    bound("stem", r"\((x - h)^<<power>> + k\)"),
]


def check_l18() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q18")
    power, b, c = inputs(item, "power", "b", "c", task=L18_TASK, bindings=L18_BINDINGS)
    need(power == 2, "this check reads a square")
    # Method 1: match the x-term, then the constant.
    h = b / 2
    k = c - h * h
    by_matching = h + k
    # Method 2: for each whole h the constant k is the value of the quadratic at x = h; the identity
    # must then hold at seven more points, and only one h survives.
    survivors = []
    for h2 in range(-30, 31):
        k2 = Fraction(h2) ** 2 - b * h2 + c
        if all((x - h2) ** 2 + k2 == x * x - b * x + c for x in range(-3, 4)):
            survivors.append(Fraction(h2) + k2)
    need(survivors == [by_matching], f"the scan finds {survivors}")
    key = entry_checks(item, [by_matching])
    wrong = named_wrong(item)
    need(lib.parse(wrong["negative-h"]) == -h + k, "negative-h")
    need(lib.parse(wrong["reports-k-only"]) == k, "reports-k-only")
    need(
        lib.parse(wrong["subtracts-the-linear-coefficient"]) == c - b,
        "subtracts-the-linear-coefficient",
    )
    return record(
        "exact",
        f"(x - {h})^2 + {k}, h + k = {by_matching}",
        ["terms of the expanded square matched", "scan of whole h with the identity tested"],
        key,
    )


# -- m2-lower q19: what a randomized volunteer experiment supports ---------------------------------

L19_TASK = "Which of the following conclusions is best supported by the study?"
L19_BINDINGS = [
    bound("stem", "<<volunteers>> volunteers from the Ridgeway Running Club"),
    bound("stem", "<<group>> of the volunteers wore a new insole design"),
    bound(
        "stem", "the other <<group>> wore their usual insoles during a <<distance>>-kilometer race"
    ),
]


def stem_text(item: dict[str, Any]) -> str:
    return " ".join(b["text"] for b in item["stem"] if b["type"] == "paragraph")


L19_RESULT = re.compile(
    r"Afterward, the volunteers who wore the new design reported (lower|higher) fatigue, on "
    r"average, and the difference was greater than would be expected by chance alone\."
)
L19_DESIGN = re.compile(
    r"By random assignment, (\d+) of the volunteers wore a new insole design, and the other (\d+) "
    r"wore their usual insoles during a (\d+)-kilometer race\."
)
L19_CLAIMS = [
    (
        "all-runners",
        re.compile(
            r"The new insole design (lowers|raises) reported fatigue, on average, "
            r"for all runners everywhere\."
        ),
    ),
    (
        "club",
        re.compile(
            r"Membership in the running club, not the insole design, (lowered|raised) the "
            r"volunteers' reported fatigue\."
        ),
    ),
    (
        "selection",
        re.compile(
            r"The new insole design has no effect on reported fatigue, because the volunteers "
            r"were not randomly selected\."
        ),
    ),
    (
        "volunteers",
        re.compile(
            r"Among these volunteers, the new insole design (lowered|raised) reported fatigue, on "
            r"average, compared with usual insoles\."
        ),
    ),
]
L19_VERB = {"lower": ("lowers", "lowered"), "higher": ("raises", "raised")}


def l19_claim(text: str) -> tuple[str, str | None]:
    """(kind, verb) of an option, which must be one of the four complete statements."""
    for kind, form in L19_CLAIMS:
        match = form.fullmatch(text)
        if match:
            return kind, (match.group(1) if match.groups() else None)
    raise CheckFailure(f"cannot read the claim {text!r} as one of the four complete statements")


def l19_derived(item: dict[str, Any]) -> list[str]:
    """Method 1: what the stem supports, and which options say exactly that. The result clause
    gives the group, the direction and the affirmative comparison with chance, the assignment is
    random and covers every volunteer, and the claim must name the insole design as the cause, be
    limited to these volunteers and carry the direction of the reported result."""
    stem = stem_text(item)
    result = L19_RESULT.search(stem)
    need(
        result is not None,
        "the stem's result is not that the new design's group reported a difference beyond chance",
    )
    design = L19_DESIGN.search(stem)
    need(
        design is not None,
        "the stem does not say that the new design and usual insoles were randomly assigned",
    )
    need(
        design.group(1) == design.group(2) and "recruited" in stem,
        "the stem does not describe two equal groups of volunteers",
    )
    verb = L19_VERB[result.group(1)][1]
    supported = [
        k for k, text in item["options"].items() if l19_claim(text) == ("volunteers", verb)
    ]
    return supported


def l19_eliminated(item: dict[str, Any]) -> tuple[list[str], dict[str, str]]:
    """Method 2: eliminate each option for its own flaw, with the direction read from the stem on
    its own; the options with no flaw are what is left."""
    stem = stem_text(item)
    said = re.search(
        r"the volunteers who wore (the new design|their usual insoles) reported (lower|higher) "
        r"fatigue",
        stem,
    )
    need(
        said is not None and said.group(1) == "the new design",
        "the stem's result is not about the volunteers who wore the new design",
    )
    need(
        re.search(r"(?<!no )greater than would be expected by chance alone", stem) is not None,
        "the stem does not say that the difference is beyond chance",
    )
    need(
        "By random assignment, " in stem, "the stem does not say the groups were assigned at random"
    )
    plural, past = L19_VERB[said.group(2)]
    opposite = L19_VERB["higher" if said.group(2) == "lower" else "lower"][1]
    flaws: dict[str, str] = {}
    for k, text in item["options"].items():
        if (
            text == f"The new insole design {plural} reported fatigue, on average, "
            "for all runners everywhere."
        ):
            flaws[k] = "scope beyond the volunteers"
        elif text == (
            f"Membership in the running club, not the insole design, {past} the volunteers' "
            "reported fatigue."
        ):
            flaws[k] = "a trait both groups share cannot explain a difference between them"
        elif text == (
            "The new insole design has no effect on reported fatigue, because the volunteers were "
            "not randomly selected."
        ):
            flaws[k] = "random selection is not what supports a cause"
        elif re.search(rf"\b{opposite}\b", text):
            flaws[k] = "the direction contradicts the reported result"
    return [k for k in item["options"] if k not in flaws], flaws


def check_l19() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q19")
    volunteers, group, distance = inputs(
        item, "volunteers", "group", "distance", task=L19_TASK, bindings=L19_BINDINGS
    )
    need(2 * group == volunteers and distance > 0, "two equal groups cover every volunteer")
    keyed(item, l19_derived(item))
    unflawed, flaws = l19_eliminated(item)
    keyed(item, unflawed)
    wrong = named_wrong(item)
    need(flaws[wrong["generalizes-beyond-the-volunteers"]].startswith("scope"), "generalizes")
    need(flaws[wrong["credits-the-shared-trait"]].startswith("a trait"), "credits-the-shared-trait")
    need(
        flaws[wrong["confuses-selection-with-assignment"]].startswith("random selection"),
        "selection",
    )
    return record(
        "structural",
        "random assignment supports a cause among these volunteers, and no further",
        [
            "conclusion derived from the stem's design and result",
            "each wrong option eliminated for its own flaw",
        ],
    )


# -- m2-lower q20: the center and radius of a circle -----------------------------------------------

L20_TASK = r"What is the value of \(a + b + r\)?"
L20_BINDINGS = [bound("stem", r"\(x^<<power>> + y^<<power>> - <<p>>x + <<q>>y = -<<c>>\)")]


def check_l20() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q20")
    power, p, q, c = inputs(item, "power", "p", "q", "c", task=L20_TASK, bindings=L20_BINDINGS)
    need(power == 2, "this check reads a circle")
    # Method 1: complete the square in x and in y.
    a, b = p / 2, -q / 2
    r = _exact_sqrt(-c + a * a + b * b)
    by_square = a + b + r
    # Method 2: scan whole centers and radii whose expanded equation has the same coefficients.
    found = [
        (Fraction(a2), Fraction(b2), Fraction(r2))
        for a2 in range(-20, 21)
        for b2 in range(-20, 21)
        for r2 in range(1, 41)
        if (-2 * a2, -2 * b2, a2 * a2 + b2 * b2 - r2 * r2) == (-p, q, c)
    ]
    need(found == [(a, b, r)], f"the scan finds {found}")
    options = numeric_options(item)
    key_letter(item, options, by_square)
    wrong = named_wrong(item)
    need(options[wrong["negates-the-center"]] == -a - b + r, "negates-the-center")
    need(options[wrong["drops-the-sign-of-b"]] == a - b + r, "drops-the-sign-of-b")
    need(options[wrong["radius-squared-for-radius"]] == a + b + r * r, "radius-squared-for-radius")
    return record(
        "exact",
        f"center ({a}, {b}), radius {r}, a + b + r = {by_square}",
        ["completing the square", "scan of whole centers and radii"],
    )


# -- m2-lower q21: values of k for which a system has a solution -----------------------------------

L21_TASK = (
    r"which of the following describes all values of \(k\) for which the system has at least one "
    r"solution \((x, y)\)?"
)
L21_BINDINGS = [
    bound("stem", r"\(y > <<m>>x - <<c1>>\)"),
    bound("stem", r"\(y < <<m>>x + <<d>>k - <<c2>>\)"),
]


def check_l21() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q21")
    m, c1, d, c2 = inputs(item, "m", "c1", "d", "c2", task=L21_TASK, bindings=L21_BINDINGS)
    options = {letter: inequality_text(t, "k") for letter, t in item["options"].items()}
    # Method 1: the boundaries are parallel, so a solution exists when the upper one is higher:
    # d*k - c2 > -c1, which is k > (c2 - c1) / d.
    edge = (c2 - c1) / d
    keyed(item, [k for k, s in options.items() if s == (">", edge)])
    # Method 2: for each k on a half-integer grid, look for a point between the lines (the
    # midpoint of the strip at x = 0 and at x = 1) that meets both strict inequalities.
    grid = [Fraction(n, 2) for n in range(-20, 41)]

    def solvable(k: Fraction) -> bool:
        for x in (Fraction(0), Fraction(1)):
            low, high = m * x - c1, m * x + d * k - c2
            y = (low + high) / 2
            if y > low and y < high:
                return True
        return False

    truth = [solvable(k) for k in grid]
    keyed(
        item,
        [k for k, (s, e) in options.items() if [holds(s, v, e) for v in grid] == truth],
    )
    wrong = named_wrong(item)
    need(options[wrong["includes-the-boundary-value"]] == (">=", edge), "includes-the-boundary")
    need(options[wrong["reverses-the-inequality"]] == ("<", edge), "reverses-the-inequality")
    need(options[wrong["does-not-divide-by-the-coefficient"]] == (">", c2 - c1), "no division")
    return record(
        "exact",
        f"3k - 12 > -3, k > {edge}",
        [
            "intercepts of the parallel boundaries compared",
            "a point between the lines sought for each k",
        ],
    )


# -- m2-lower q22: the minimum of a quadratic given its zeros and a point --------------------------

L22_TASK = r"What is the minimum value of \(f\)?"
L22_BINDINGS = [
    bound("stem", r"\(f(x) = a(x - <<r1>>)(x + <<r2>>)\)"),
    bound("stem", r"\((<<px>>, -<<py>>)\)"),
]


def scale_from_point(r1: Fraction, r2: Fraction, px: Fraction, py: Fraction) -> Fraction:
    """The scale a of a(x - r1)(x + r2) from the value -py it takes at px, by solving for it."""
    return -py / ((px - r1) * (px + r2))


def scales_by_substitution(
    r1: Fraction, r2: Fraction, px: Fraction, py: Fraction
) -> list[Fraction]:
    """Every scale on a half-integer grid for which the point lies on the graph, found by putting
    each candidate into the function at px; nothing here solves for the scale."""
    grid = [Fraction(n, 2) for n in range(-120, 121) if n != 0]
    return [a for a in grid if a * (px - r1) * (px + r2) == -py]


def check_l22() -> dict[str, Any]:
    item = load("sat-1-m2-lower-q22")
    r1, r2, px, py = inputs(item, "r1", "r2", "px", "py", task=L22_TASK, bindings=L22_BINDINGS)
    # Method 1: the scale factor from the point, then the value halfway between the zeros.
    a = scale_from_point(r1, r2, px, py)
    need(a > 0, "the parabola opens upward")
    vertex_x = (r1 - r2) / 2
    by_vertex = a * (vertex_x - r1) * (vertex_x + r2)
    # Method 2: the scale found on its own by substituting candidate scales into the given point,
    # then the expansion a x^2 + b x + c with that scale (minimum c - b^2 / (4a)) and a scan.
    found = scales_by_substitution(r1, r2, px, py)
    need(len(found) == 1, f"the substitution search finds the scales {found}")
    need(found == [a], f"the point gives the scale {found} by search but {a} by solving")
    b2, c2 = found[0] * (r2 - r1), -found[0] * r1 * r2
    by_expansion = c2 - b2 * b2 / (4 * found[0])
    scan = min(found[0] * (x - r1) * (x + r2) for x in (Fraction(n, 2) for n in range(-40, 41)))
    need(by_vertex == by_expansion == scan, f"{by_vertex}, {by_expansion} and {scan} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_vertex)
    wrong = named_wrong(item)
    need(options[wrong["reports-the-given-point"]] == -py, "reports-the-given-point")
    need(options[wrong["ignores-the-scale-factor"]] == (vertex_x - r1) * (vertex_x + r2), "a = 1")
    need(
        options[wrong["uses-the-distance-between-the-zeros"]] == -a * (r1 + r2) ** 2,
        "uses-the-distance-between-the-zeros",
    )
    # Two options lie below the value at the given point, so that point cannot rule out the rest.
    need(
        sum(1 for v in options.values() if v < -py) == 2 and by_vertex < -py,
        "exactly two options, the key among them, are below the value at the given point",
    )
    return record(
        "exact",
        f"a = {a}, vertex at x = {vertex_x}, minimum {by_vertex}",
        [
            "scale from the point, value between the zeros",
            "scale by substitution, expanded form, a scan",
        ],
    )


CHECKS = {
    "sat-1-m1-q01": check_q01,
    "sat-1-m1-q02": check_q02,
    "sat-1-m1-q03": check_q03,
    "sat-1-m1-q04": check_q04,
    "sat-1-m1-q05": check_q05,
    "sat-1-m1-q06": check_q06,
    "sat-1-m1-q07": check_q07,
    "sat-1-m1-q08": check_q08,
    "sat-1-m1-q09": check_q09,
    "sat-1-m1-q10": check_q10,
    "sat-1-m1-q11": check_q11,
    "sat-1-m1-q12": check_q12,
    "sat-1-m1-q13": check_q13,
    "sat-1-m1-q14": check_q14,
    "sat-1-m1-q15": check_q15,
    "sat-1-m1-q16": check_q16,
    "sat-1-m1-q17": check_q17,
    "sat-1-m1-q18": check_q18,
    "sat-1-m1-q19": check_q19,
    "sat-1-m1-q20": check_q20,
    "sat-1-m1-q21": check_q21,
    "sat-1-m1-q22": check_q22,
    "sat-1-m2-lower-q01": check_l01,
    "sat-1-m2-lower-q02": check_l02,
    "sat-1-m2-lower-q03": check_l03,
    "sat-1-m2-lower-q04": check_l04,
    "sat-1-m2-lower-q05": check_l05,
    "sat-1-m2-lower-q06": check_l06,
    "sat-1-m2-lower-q07": check_l07,
    "sat-1-m2-lower-q08": check_l08,
    "sat-1-m2-lower-q09": check_l09,
    "sat-1-m2-lower-q10": check_l10,
    "sat-1-m2-lower-q11": check_l11,
    "sat-1-m2-lower-q12": check_l12,
    "sat-1-m2-lower-q13": check_l13,
    "sat-1-m2-lower-q14": check_l14,
    "sat-1-m2-lower-q15": check_l15,
    "sat-1-m2-lower-q16": check_l16,
    "sat-1-m2-lower-q17": check_l17,
    "sat-1-m2-lower-q18": check_l18,
    "sat-1-m2-lower-q19": check_l19,
    "sat-1-m2-lower-q20": check_l20,
    "sat-1-m2-lower-q21": check_l21,
    "sat-1-m2-lower-q22": check_l22,
}


# -- module m2-upper (22 slots) -----------------------------------------------------------------
# The harder second-stage Math module of sat-1. Same pattern as m1: every number comes from the
# record's params, every key is recomputed by two routes that share no code, every named wrong
# value or option is reproduced, a figure is read back, a student-produced response gets its
# accepted forms, and a calculator path is checked step by step against the mathematics.

U = "sat-1-m2-upper-q{:02d}"


def lu(number: int) -> dict[str, Any]:
    return load(U.format(number))


def drawn_curve(svg: str, curve: str) -> list[tuple[float, float]]:
    """The polyline of a drawn curve, converted from pixels back to graph coordinates."""
    root = ET.fromstring(svg)
    ns = "{http://www.w3.org/2000/svg}"
    frame = next(e for e in root.iter(f"{ns}g") if e.get("id") == "frame")
    left, top, scale = (float(frame.get(k)) for k in ("data-left", "data-top", "data-scale"))
    xmin, ymax = float(frame.get("data-xmin")), float(frame.get("data-ymax"))
    line = next(e for e in root.iter(f"{ns}polyline") if e.get("data-curve") == curve)
    points = []
    for pair in line.get("points", "").split():
        px, py = (float(v) for v in pair.split(","))
        points.append((xmin + (px - left) / scale, ymax - (py - top) / scale))
    need(len(points) > 10, f"curve {curve} is not drawn")
    return points


def read_at(points: list[tuple[float, float]], x: float) -> float:
    """The height of a drawn polyline at `x`, by linear interpolation between its vertices."""
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise CheckFailure(f"x = {x} is outside the drawn curve")


def numbers_in(text: str) -> list[float]:
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", text)]


def points_in(text: str) -> list[tuple[float, float]]:
    pattern = r"\((-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?)\)"
    return [(float(a), float(b)) for a, b in re.findall(pattern, text)]


def tidy(value: float) -> str:
    """A readout number as a path writes it: at most three decimals, no trailing zeros."""
    return f"{value:.3f}".rstrip("0").rstrip(".")


def exact_root(value: Fraction) -> Fraction:
    """The exact square root of a non-negative rational that is the square of a rational."""
    num, den = value.numerator, value.denominator
    rn, rd = isqrt(num), isqrt(den)
    need(num >= 0 and rn * rn == num and rd * rd == den, f"{value} is not a rational square")
    return Fraction(rn, rd)


def figure_svg(item: dict[str, Any]) -> str:
    return (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")


def stem_says(item: dict[str, Any], *clauses: str) -> None:
    """Each clause the question depends on and no binding pins is in the stem word for word, so a
    reversed claim, the wrong variable or a dropped condition changes the item and fails here."""
    stem = " ".join(b["text"] for b in item["stem"] if b["type"] == "paragraph")
    for clause in clauses:
        need(clause in stem, f"the stem no longer says {clause!r}")


def stem_sentences(item: dict[str, Any], *sentences: str) -> None:
    """Each sentence is a whole sentence of the stem, word for word: a negation, a swapped group, a
    changed unit or a changed vertex order leaves the substring behind and still fails here."""
    stem = " ".join(b["text"] for b in item["stem"] if b["type"] == "paragraph")
    have = re.split(r"(?<=[.?!])\s+(?=[A-Z])", stem)
    for sentence in sentences:
        need(sentence in have, f"the stem has no sentence {sentence!r}")


_NUMBER = r"(-?\d+(?:\.\d+)?)"
WINDOW = re.compile(rf"x from {_NUMBER} to {_NUMBER} and y from {_NUMBER} to {_NUMBER}")


def window_shows(item: dict[str, Any], index: int, points: list[tuple[float, float]]) -> None:
    """The window a path sets (in step `index` or an earlier one) shows every point it reads."""
    text = " ".join(str(s["reads"]) for s in item["calculator_path"][: index + 1])
    found = WINDOW.search(text)
    need(found is not None, f"calculator steps up to {index + 1} set no window: {text!r}")
    x0, x1, y0, y1 = (float(v) for v in found.groups())  # type: ignore[union-attr]
    for px, py in points:
        need(
            x0 <= px <= x1 and y0 <= py <= y1,
            f"the window x {x0} to {x1}, y {y0} to {y1} does not show ({px}, {py})",
        )


# -- q01: the distance between the x-intercepts of a parabola read from its graph ----------------

U01_TASK = (
    r"What is the distance, in units, between the two points where the graph crosses the "
    r"\(x\)-axis?"
)
U01_BINDINGS = [
    bound("figure", "(x-<<h>>)^<<power>>-<<k>>", "curves.g.expr"),
    bound("figure", "y = g(x)", "curves.g.label"),
]


def crossings_of(points: list[tuple[float, float]]) -> list[float]:
    """Where a drawn polyline crosses y = 0, interpolated between the vertices that straddle it."""
    found = []
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if (y0 < 0 <= y1) or (y0 > 0 >= y1):
            found.append(x0 + (0 - y0) * (x1 - x0) / (y1 - y0))
    return found


def check_u01() -> dict[str, Any]:
    item = lu(1)
    h, power, k = inputs(item, "h", "power", "k", task=U01_TASK, bindings=U01_BINDINGS)
    need(power == 2 and k > 0, "this check reads a parabola that crosses the x-axis twice")
    spec = spec_of(item)
    need(
        spec["curves"][0]["expr"] == f"(x-{h})^{power}-{k}", "the figure's curve is not the params"
    )
    svg = figure_svg(item)
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    # Method 1: the exact crossings, h plus and minus the square root of k, and their distance.
    root = exact_root(k)
    exact = (h + root) - (h - root)
    # Method 2: the two places where the drawn polyline meets y = 0, read back from its pixels, and
    # the option that lies closest to their distance.
    crossings = crossings_of(drawn_curve(svg, "g"))
    need(len(crossings) == 2, f"the drawing crosses the x-axis {len(crossings)} times, not twice")
    read = crossings[1] - crossings[0]
    need(abs(read - float(exact)) < 0.05, f"the drawing reads {read:.3f} between its crossings")
    options = numeric_options(item)
    near = sorted(options, key=lambda letter: abs(float(options[letter]) - read))
    need(
        abs(float(options[near[1]]) - read) > 0.5,
        "two options lie near the distance the graph shows",
    )
    keyed(item, [near[0]])
    key_letter(item, options, exact)
    # The text alternative alone must be enough to answer: it names both crossings, and the distance
    # of those two named crossings is the key.
    said = re.findall(
        r"crosses the x-axis from (?:above to below|below to above) at x = (\S+?)[ .]",
        item["figure"]["long_description"].replace("−", "-"),
    )
    need(len(said) == 2, f"the long description names {len(said)} crossings, not two")
    need(
        abs(Fraction(said[1]) - Fraction(said[0])) == exact,
        "the crossings the long description names are not the ones the key measures",
    )
    wrong = named_wrong(item)
    need(options[wrong["reads-the-vertex-x"]] == h, "reads-the-vertex-x is not the vertex abscissa")
    need(options[wrong["reads-one-crossing"]] == h + root, "reads-one-crossing is not x = h + root")
    need(options[wrong["reads-the-depth"]] == k, "reads-the-depth is not the depth of the minimum")
    return record(
        "structural",
        f"g(x) = (x - {int(h)})^2 - {int(k)}: crossings {h - root} and {h + root}, gap {exact}",
        ["exact crossings from the vertex form", "drawn curve read back from its pixels"],
    )


# -- q02: a linear equation with a fractional coefficient ---------------------------------------

U02_TASK = r"what is the value of \(x\)?"
U02_BINDINGS = [bound("stem", r"\(\frac{<<num>>}{<<den>>}(x - <<shift>>) = <<rhs>>\)")]


def check_u02() -> dict[str, Any]:
    item = lu(2)
    num, den, shift, rhs = inputs(
        item, "num", "den", "shift", "rhs", task=U02_TASK, bindings=U02_BINDINGS
    )
    # Method 1: undo the multiplication, then the subtraction.
    by_algebra = rhs * den / num + shift
    # Method 2: scan whole numbers and test the equation itself.
    scan = [Fraction(x) for x in range(-100, 201) if Fraction(num, den) * (x - shift) == rhs]
    need(scan == [by_algebra], f"the scan finds {scan}, the algebra {by_algebra}")
    options = numeric_options(item)
    key_letter(item, options, by_algebra)
    wrong = named_wrong(item)
    need(options[wrong["subtracts-the-shift"]] == rhs * den / num - shift, "subtracts-the-shift")
    need(options[wrong["stops-at-the-bracket"]] == rhs * den / num, "stops-at-the-bracket")
    need(options[wrong["ignores-the-coefficient"]] == rhs + shift, "ignores-the-coefficient")
    return record(
        "exact",
        f"{int(num)}/{int(den)}(x - {int(shift)}) = {int(rhs)}, x = {by_algebra}",
        ["undo the coefficient, then the subtraction", "scan of whole numbers, equation tested"],
    )


# -- q03: the area of a pentagon made of a rectangle and a triangle (geometry figure) ------------

U03_TASK = "What is the area, in square inches, of the pane?"
U03_BINDINGS = [
    bound("figure", "<<width>>", "segments.ab.label"),
    bound("figure", "<<wall>>", "segments.bc.label"),
    bound("figure", "<<slant>>", "segments.cd.label"),
    bound("figure", "<<slant>>", "segments.de.label"),
    bound("figure", "<<wall>>", "segments.ea.label"),
    bound("figure", "<<rise>>", "segments.df.label"),
    bound("figure", "Pentagon ABCDE with height DF", "title"),
    bound("path", "<<width>>*<<wall>>+<<width>>*<<rise>>/2"),
]


def corners_of(spec: dict[str, Any]) -> dict[str, tuple[Fraction, Fraction]]:
    return {p["id"]: (Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]}


def side_lengths(spec: dict[str, Any]) -> dict[str, Fraction]:
    corners = corners_of(spec)
    out = {}
    for s in spec["segments"]:
        (x1, y1), (x2, y2) = corners[s["from"]], corners[s["to"]]
        out[s["from"] + s["to"]] = exact_root((x2 - x1) ** 2 + (y2 - y1) ** 2)
    return out


def check_u03() -> dict[str, Any]:
    item = lu(3)
    width, wall, slant, rise = inputs(
        item, "width", "wall", "slant", "rise", task=U03_TASK, bindings=U03_BINDINGS
    )
    stem_sentences(
        item,
        r"A glass pane is cut in the shape of pentagon \(ABCDE\), shown in the figure.",
        r"Quadrilateral \(ABCE\) is a rectangle, point \(F\) is the midpoint of \(EC\), and "
        r"\(DF\) is perpendicular to \(EC\).",
        "The lengths are given in inches.",
    )
    spec = spec_of(item)
    need(
        sat_figures.check_svg(spec, figure_svg(item)) == [], "the drawn SVG disagrees with its spec"
    )
    corners = corners_of(spec)
    (ax, ay), (bx, by), (cx, cy) = corners["A"], corners["B"], corners["C"]
    (dx, dy), (ex, ey), (fx, fy) = corners["D"], corners["E"], corners["F"]
    # The labels are the lengths of the drawn sides, and the stem's statements hold in the drawing:
    # ABCE is a rectangle, F is the midpoint of EC and DF is perpendicular to EC.
    lengths = side_lengths(spec)
    need(
        [lengths[s] for s in ("AB", "BC", "CD", "DE", "EA", "DF")]
        == [width, wall, slant, slant, wall, rise],
        "a labelled side is not the side drawn",
    )
    need((bx - ax) * (ex - ax) + (by - ay) * (ey - ay) == 0, "angle A is not a right angle")
    need((ax - bx) * (cx - bx) + (ay - by) * (cy - by) == 0, "angle B is not a right angle")
    need((cx - ex, cy - ey) == (bx - ax, by - ay), "ABCE is not a rectangle")
    need((fx, fy) == ((ex + cx) / 2, (ey + cy) / 2), "F is not the midpoint of EC")
    need((dx - fx) * (cx - ex) + (dy - fy) * (cy - ey) == 0, "DF is not perpendicular to EC")
    # Method 1: the rectangle plus the triangle on its top side, from the labelled lengths.
    by_pieces = width * wall + width * rise / 2
    # Method 2: the shoelace formula on the five drawn corners.
    by_shoelace = shoelace([corners[c] for c in "ABCDE"])
    need(by_pieces == by_shoelace, f"{by_pieces} and {by_shoelace} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_pieces)
    wrong = named_wrong(item)
    outline = sum((lengths[s] for s in ("AB", "BC", "CD", "DE", "EA")), Fraction(0))
    need(options[wrong["perimeter-for-area"]] == outline, "perimeter-for-area")
    need(options[wrong["rectangle-only"]] == width * wall, "rectangle-only")
    need(
        options[wrong["slant-side-as-height"]] == width * wall + width * slant / 2,
        "slant-side-as-height",
    )
    path_is(item, "evaluate")
    path_exprs(item, f"{int(width)}*{int(wall)}+{int(width)}*{int(rise)}/2")
    calc_reads(item, 0, 0.0, by_pieces)
    return record(
        "exact",
        f"{int(width)} x {int(wall)} + (1/2)({int(width)})({int(rise)}) = {by_pieces}",
        ["rectangle plus triangle from the labels", "shoelace formula on the drawn corners"],
    )


# -- q04: a conditional probability from a two-way table ----------------------------------------

U04_TASK = "What is the probability that the selected resident is a student?"
U04_COLUMNS = ["Commuter type", "Bus", "Bicycle", "Car"]
U04_ROWS = ["Student", "Employee", "Retiree"]
U04_STEM = (
    "A transit agency conducted a commuter survey of <<total>> residents. Each resident chose "
    "exactly one way to commute and is a student, an employee or a retiree. The results are shown "
    "in the table."
)


def u04_bindings() -> list[Binding]:
    out = [bound("stem", U04_STEM, "0")]
    out += [bound("stem", name, f"1.columns.{i}") for i, name in enumerate(U04_COLUMNS)]
    for r, name in enumerate(U04_ROWS):
        out.append(bound("stem", name, f"1.rows.{r}.0"))
        out += [bound("stem", f"<<n{r}{c}>>", f"1.rows.{r}.{c}") for c in (1, 2, 3)]
    out.append(
        bound("stem", "One of the residents who commute by bicycle is selected at random.", "2")
    )
    return out


def check_u04() -> dict[str, Any]:
    item = lu(4)
    names = ["total"] + [f"n{r}{c}" for r in range(3) for c in (1, 2, 3)]
    values = inputs(item, *names, task=U04_TASK, bindings=u04_bindings())
    total = values[0]
    grid = [[values[1 + 3 * r + c] for c in range(3)] for r in range(3)]
    table = item["stem"][1]
    need(
        table["columns"] == U04_COLUMNS,
        "the table headers do not identify commuter types and modes",
    )
    alt_rows = [
        f"{table['columns'][0]} {row[0]}, "
        + ", ".join(f"{name} {value}" for name, value in zip(table["columns"][1:], row[1:]))
        for row in table["rows"]
    ]
    expected_alt = ". ".join(alt_rows) + "."
    need(table["alt"] == expected_alt, "the table accessibility text does not match its cells")
    need(
        [[Fraction(cell) for cell in row[1:]] for row in table["rows"]] == grid,
        "the table of the stem is not the params",
    )
    need(sum(sum(row) for row in grid) == total, "the cells do not add up to the stated total")
    bike = 1  # the column the question names
    # Method 1: the column total and the student cell, as fractions.
    by_column = grid[0][bike] / sum(row[bike] for row in grid)
    # Method 2: list every surveyed resident as a (type, mode) pair and count.
    residents = [(r, c) for r in range(3) for c in range(3) for _ in range(int(grid[r][c]))]
    need(len(residents) == total, "the list of residents is not the surveyed total")
    cyclists = [r for r, c in residents if c == bike]
    by_list = Fraction(sum(1 for r in cyclists if r == 0), len(cyclists))
    need(by_column == by_list, f"{by_column} and {by_list} disagree")
    key = entry_checks(item, [by_column])
    wrong = named_wrong(item)
    student_total = sum(grid[0])
    expected = {
        "divides-by-all-residents": grid[0][bike] / total,
        "conditions-on-the-row": grid[0][bike] / student_total,
        "ignores-the-condition": student_total / total,
    }
    for error, value in expected.items():
        need(lib.parse(wrong[error]) == value, f"{error} is not {value}")
    need(student_total != sum(row[bike] for row in grid), "the row and column totals must differ")
    return record(
        "exact",
        f"{grid[0][bike]} students of {sum(row[bike] for row in grid)} bicycle commuters",
        ["column total and the student cell", "the 200 residents listed and counted"],
        key,
    )


# -- q05: when a quadratic model reaches zero ---------------------------------------------------

U05_TASK = "how many seconds after it is fired does the flare reach the water?"
U05_BINDINGS = [bound("stem", r"\(h(t) = -<<a>>t^<<power>> + <<b>>t + <<c>>\)")]


def quadratic_roots(p: Fraction, q: Fraction) -> list[Fraction]:
    """The real roots of t^2 + p t + q = 0, by the exact square root of the discriminant."""
    root = exact_root(p * p - 4 * q)
    return sorted({(-p + root) / 2, (-p - root) / 2})


def check_u05() -> dict[str, Any]:
    item = lu(5)
    a, power, b, c = inputs(item, "a", "power", "b", "c", task=U05_TASK, bindings=U05_BINDINGS)
    need(power == 2, "this check reads a quadratic")
    # Method 1: divide -a t^2 + b t + c = 0 by -a and use the exact discriminant.
    roots = quadratic_roots(-b / a, -c / a)
    positive = [t for t in roots if t > 0]
    need(len(positive) == 1, f"{roots} do not have one positive root")
    # Method 2: scan whole seconds and evaluate the height model itself.
    scan = [Fraction(t) for t in range(0, 300) if -a * t * t + b * t + c == 0]
    need(scan == positive, f"the scan finds {scan}, the factoring {positive}")
    options = numeric_options(item)
    key_letter(item, options, positive[0])
    wrong = named_wrong(item)
    slipped = [t for t in quadratic_roots(b / a, -c / a) if t > 0]  # the middle sign left unchanged
    need(options[wrong["sign-slip-dividing-by-negative"]] == slipped[0], "sign-slip root")
    need(options[wrong["time-of-maximum-height"]] == b / (2 * a), "time-of-maximum-height")
    need(options[wrong["launch-height-as-time"]] == c, "launch-height-as-time")
    return record(
        "exact",
        f"-{int(a)}t^2 + {int(b)}t + {int(c)} = 0 at t = {positive[0]}",
        ["factoring from the exact discriminant", "scan of whole seconds on the model"],
    )


# -- q06: the starting value of a filling tank from a partly drawn line (spr) --------------------

U06_TASK = "What is the one-time fee, in dollars?"
U06_BINDINGS = [
    bound("figure", "<<start>>+<<rate>>*x", "curves.f.expr"),
    bound("figure", "Total cost", "curves.f.label"),
]


def check_u06() -> dict[str, Any]:
    item = lu(6)
    start, rate = inputs(item, "start", "rate", task=U06_TASK, bindings=U06_BINDINGS)
    stem_sentences(
        item,
        "A kayak rental shop charges a one-time fee plus a fixed amount for each hour.",
        r"The graph shows the total cost, in dollars, \(y\), of renting a kayak for \(x\) hours, "
        "for part of the possible rental times.",
    )
    spec = spec_of(item)
    need(spec["curves"][0]["expr"] == f"{start}+{rate}*x", "the curve is not the params")
    svg = figure_svg(item)
    need(sat_figures.check_svg(spec, svg) == [], "the drawing disagrees with its spec")
    first = Fraction(str(spec["curves"][0]["domain"][0]))
    need(first > 0 and Fraction(str(spec["window"]["x"][0])) == 0, "the drawn line must start late")
    marked = [(Fraction(str(p["x"])), Fraction(str(p["y"]))) for p in spec["points"]]
    # Method 1: slope and starting value from the two marked points.
    (x1, y1), (x2, y2) = marked
    slope = (y2 - y1) / (x2 - x1)
    by_points = y1 - slope * x1
    need((by_points, slope) == (start, rate), "the marked points are not on the params' line")
    # Method 2: the two ends of the drawn polyline, read from its pixels, extended back to x = 0.
    points = drawn_curve(svg, "f")
    (px0, py0), (px1, py1) = points[0], points[-1]
    drawn_slope = (py1 - py0) / (px1 - px0)
    by_pixels = py0 - drawn_slope * px0
    need(abs(by_pixels - float(by_points)) < 0.05, f"the drawing gives {by_pixels:.3f} at x = 0")
    key = entry_checks(item, [by_points])
    wrong = named_wrong(item)
    need(lib.parse(wrong["rate-for-fee"]) == rate, "rate-for-fee")
    need(lib.parse(wrong["first-drawn-point"]) == start + rate * first, "first-drawn-point")
    need(lib.parse(wrong["first-marked-point"]) == y1, "first-marked-point")
    return record(
        "structural",
        f"y = {int(start)} + {int(rate)}x, fee {by_points} at x = 0",
        ["slope and intercept from the two marked points", "line read back from the drawn pixels"],
        key,
    )


# -- q07: an absolute value meets a line (spr, graph calculator) --------------------------------

U07_TASK = r"What is the horizontal distance between \(M\) and \(V\)?"
U07_BINDINGS = [
    bound("stem", r"\(y = \lvert <<a>>x - <<b>> \rvert\)"),
    bound("stem", r"\(y = x + <<c>>\)"),
    bound("path", "abs(<<a>>*x-<<b>>)"),
    bound("path", "x+<<c>>"),
]


def check_u07() -> dict[str, Any]:
    item = lu(7)
    a, b, c = inputs(item, "a", "b", "c", task=U07_TASK, bindings=U07_BINDINGS)
    # Method 1: solve both absolute-value cases, then take the horizontal offset from their
    # midpoint to the V's vertex.
    xs = [(b + c) / (a - 1), (b - c) / (a + 1)]  # a x - b = x + c and -(a x - b) = x + c
    need(all(x + c >= 0 for x in xs) and len(set(xs)) == 2, f"the cases give {xs}")
    midpoint_x = sum(xs, Fraction(0)) / 2
    vertex_x = b / a
    by_cases = abs(midpoint_x - vertex_x)
    # Method 2: every rational with a denominator up to 6 on a wide range, tested on the equation.
    grid = {Fraction(n, d) for d in range(1, 7) for n in range(-60 * d, 60 * d + 1)}
    found = sorted(x for x in grid if abs(a * x - b) == x + c)
    need(found == sorted(xs), f"the scan finds {found}, the cases {sorted(xs)}")
    by_scan = abs(sum(found, Fraction(0)) / 2 - vertex_x)
    need(by_cases == by_scan, "the two methods disagree")
    key = entry_checks(item, [by_cases])
    wrong = named_wrong(item)
    need(lib.parse(wrong["reports-midpoint-x"]) == midpoint_x, "reports-midpoint-x")
    need(
        lib.parse(wrong["uses-half-intersection-span"]) == abs(xs[1] - xs[0]) / 2,
        "uses-half-intersection-span",
    )
    y_midpoint = sum((x + c for x in xs), Fraction(0)) / 2
    need(lib.parse(wrong["uses-vertical-distance"]) == y_midpoint, "uses-vertical-distance")
    # The calculator path: the V first, then the line and its two crossings, checked against the
    # curves themselves.
    path_is(item, "plot", "plot")
    path_exprs(item, f"abs({int(a)}*x-{int(b)})", f"x+{int(c)}")
    vertex = float(b / a)
    need(
        str(item["calculator_path"][0]["reads"])
        == f"a V-shaped curve with its lowest point at ({tidy(vertex)}, 0)",
        "the first readout is not the V and its lowest point",
    )
    curve = bc_calc_expr.compile_expr(item["calculator_path"][0]["expr"])
    straight = bc_calc_expr.compile_expr(item["calculator_path"][1]["expr"])
    need(abs(curve(vertex)) < 1e-12 and curve(vertex + 1) > 0, "the V does not bottom out at 0")
    shown = points_in(str(item["calculator_path"][1]["reads"]))
    want = sorted((float(x), float(x + c)) for x in xs)
    need(len(shown) == 2, f"the second readout names {len(shown)} crossings, not two")
    for (sx, sy), (wx, wy) in zip(sorted(shown), want, strict=True):
        need(
            abs(sx - wx) < 6e-4 and abs(sy - wy) < 6e-4, f"({sx}, {sy}) is not ({wx:.3f}, {wy:.3f})"
        )
        need(abs(curve(sx) - straight(sx)) < 2e-3, f"the curves do not meet at x = {sx}")
    window = WINDOW.search(str(item["calculator_path"][1]["reads"]))
    need(window is not None, "the second readout sets no window")
    first, second = sorted(shown)
    need(
        str(item["calculator_path"][1]["reads"])
        == "with the window set to x from {} to {} and y from {} to {}, the line crosses the V at "
        "two points, ({}, {}) and ({}, {})".format(
            *window.groups(),  # type: ignore[union-attr]
            tidy(first[0]),
            tidy(first[1]),
            tidy(second[0]),
            tidy(second[1]),
        ),
        "the second readout is not the line and its two crossings with the V",
    )
    window_shows(item, 1, [(vertex, 0.0), *shown])
    return record(
        "exact",
        f"|{int(a)}x - {int(b)}| = x + {int(c)}: intersections x = {xs[0]} and {xs[1]}, "
        f"midpoint x = {midpoint_x}, vertex x = {vertex_x}, horizontal distance {by_cases}",
        ["the two cases of the absolute value", "rational scan of the equation itself"],
        key,
    )


# -- q08: a line from its two intercepts --------------------------------------------------------

U08_TASK = "which of the following is an equation of the line?"
U08_BINDINGS = [bound("stem", r"\(a+b=<<a_sum>>\)"), bound("stem", r"\(a-b=<<a_difference>>\)")]
STANDARD = re.compile(r"\\\((-?)(\d*)x ([+-]) (\d*)y = (-?\d+)\\\)")


def standard_form(text: str) -> tuple[Fraction, Fraction, Fraction]:
    """(A, B, C) of an option written as the inline formula `Ax + By = C`."""
    match = STANDARD.fullmatch(text)
    need(match is not None, f"the option {text!r} is not of the form Ax + By = C")
    sign_a, digits_a, sign_b, digits_b, c = match.groups()
    a = Fraction(int(digits_a) if digits_a not in ("", "-") else 1) * (-1 if sign_a else 1)
    b = Fraction(int(digits_b) if digits_b else 1) * (1 if sign_b == "+" else -1)
    return a, b, Fraction(int(c))


def check_u08() -> dict[str, Any]:
    item = lu(8)
    total, difference = inputs(item, "a_sum", "a_difference", task=U08_TASK, bindings=U08_BINDINGS)
    xi, yi = (total + difference) / 2, (difference - total) / 2
    stem_says(
        item,
        r"a line crosses the \(x\)-axis at a positive value \(a\) "
        r"and the \(y\)-axis at a negative value \(b\)",
    )
    stem_says(item, rf"\(a+b={int(total)}\) and \(a-b={int(difference)}\)")
    forms = {letter: standard_form(text) for letter, text in item["options"].items()}
    # Method 1: the intercepts each option makes, C/A and C/B.
    cross = {k: (c / a, c / b) for k, (a, b, c) in forms.items()}
    by_intercepts = [
        k for k, (u, v) in cross.items() if u > 0 > v and u + v == total and u - v == difference
    ]
    keyed(item, by_intercepts)
    # Method 2: solve the system and substitute the two intercepts into each equation.
    by_points = [
        k for k, (a, b, c) in forms.items() if a * xi + b * 0 == c and a * 0 + b * -yi == c
    ]
    keyed(item, by_points)
    wrong = named_wrong(item)
    want = {
        "intercept-magnitudes-interchanged": (yi, -xi),
        "y-intercept-sign-lost": (xi, yi),
        "x-intercept-sign-lost": (-xi, -yi),
    }
    for error, pair in want.items():
        need(
            cross[wrong[error]] == pair,
            f"{error}: option {wrong[error]} crosses at {cross[wrong[error]]}",
        )
    return record(
        "exact",
        f"x-intercept {int(xi)}, y-intercept -{int(yi)}: "
        f"{int(forms[item['key']][0])}x - {int(-forms[item['key']][1])}y = "
        f"{int(forms[item['key']][2])}",
        [
            "intercepts of each option, C/A and C/B",
            "the two derived intercepts substituted in each",
        ],
    )


# -- q09: the area of a similar triangle --------------------------------------------------------

U09_TASK = r"What is the area of triangle \(DEF\)?"
U09_BINDINGS = [
    bound("stem", r"The lengths of \(AB\) and \(DE\) sum to <<side_sum>>"),
    bound("stem", r"and \(DE\) is <<side_difference>> units longer than \(AB\)"),
    bound("stem", r"The area of triangle \(ABC\) is <<area>>"),
]


def check_u09() -> dict[str, Any]:
    item = lu(9)
    side_sum, side_difference, area = inputs(
        item, "side_sum", "side_difference", "area", task=U09_TASK, bindings=U09_BINDINGS
    )
    ab, de = (side_sum - side_difference) / 2, (side_sum + side_difference) / 2
    stem_says(
        item,
        r"Triangle \(ABC\) is similar to triangle \(DEF\), where \(A\), \(B\) and \(C\) "
        r"correspond to \(D\), \(E\) and \(F\).",
    )
    # Method 1: the area scales with the square of the ratio of corresponding sides.
    by_ratio = area * (de / ab) ** 2
    # Method 2: no ratio of the two sides is formed. A right triangle with leg AB and the area given
    # has the other leg 2 area / AB and so a tangent (the ratio of its own legs); the similar
    # triangle with leg DE has the leg DE x tangent, and its area is read by the shoelace formula.
    sides = [
        (a, side_sum - a) for a in range(1, int(side_sum)) if side_sum - 2 * a == side_difference
    ]
    need(len(sides) == 1, "expected one pair of positive integer sides")
    short, long = sides[0]
    tangent = (2 * area / short) / short
    by_legs = shoelace(
        [(Fraction(0), Fraction(0)), (long, Fraction(0)), (Fraction(0), long * tangent)]
    )
    need(by_ratio == by_legs, f"{by_ratio} and {by_legs} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_ratio)
    wrong = named_wrong(item)
    need(options[wrong["adds-the-difference-of-sides"]] == area + (de - ab), "adds-the-difference")
    need(options[wrong["ratio-of-lengths-not-squared"]] == area * de / ab, "ratio-not-squared")
    need(options[wrong["cubes-the-ratio"]] == area * (de / ab) ** 3, "cubes-the-ratio")
    return record(
        "exact",
        f"{int(area)} x ({int(de)}/{int(ab)})^2 = {by_ratio}",
        [
            "area times the square of the side ratio",
            "similar right triangle drawn from its angle tangent",
        ],
    )


# -- q10: a quotient of powers ------------------------------------------------------------------

U10_TASK = "is equivalent to which of the following?"
U10_BINDINGS = [
    bound("stem", r"\(\frac{\left((x^<<b>>/y)(<<a>>y^<<e>>/x)\right)^<<c>>}{<<d>>xy^<<e>>}\)")
]
MONOMIAL = re.compile(r"\\\((\d*)x\^(\d+)y(?:\^(\d+))?\\\)")


def monomial(text: str) -> tuple[Fraction, int, int]:
    match = MONOMIAL.fullmatch(text)
    need(match is not None, f"the option {text!r} is not a monomial c x^m y^n")
    coefficient, mx, my = match.groups()
    return Fraction(int(coefficient)), int(mx), int(my or 1)


def key_alone_agrees_most(options: dict[str, tuple[Any, ...]], key: str) -> bool:
    """Options that differ from one another in a few features: the key is given away by the
    pattern when it shares more features with the other options than any other option does."""

    def agreement(letter: str) -> int:
        return sum(
            1
            for other in options
            if other != letter
            for feature in range(len(options[letter]))
            if options[other][feature] == options[letter][feature]
        )

    scores = {letter: agreement(letter) for letter in options}
    return all(scores[key] > score for letter, score in scores.items() if letter != key)


def check_u10() -> dict[str, Any]:
    item = lu(10)
    a, b, c, d, e = inputs(item, "a", "b", "c", "d", "e", task=U10_TASK, bindings=U10_BINDINGS)
    # Method 1: the laws of exponents, factor by factor.
    by_laws = (a**c / d, int((b - 1) * c - 1), int((e - 1) * c - e))
    options = {letter: monomial(text) for letter, text in item["options"].items()}
    keyed(item, [k for k, m in options.items() if m == by_laws])

    # Method 2: evaluate the expression and each option at several exact points.
    def value(x: Fraction, y: Fraction) -> Fraction:
        return ((x**b / y) * (a * y**e / x)) ** int(c) / (d * x * y**e)

    points = [
        (Fraction(2), Fraction(3)),
        (Fraction(3), Fraction(5)),
        (Fraction(5, 2), Fraction(7, 3)),
    ]
    by_values = [
        k
        for k, (co, mx, my) in options.items()
        if all(co * x**mx * y**my == value(x, y) for x, y in points)
    ]
    keyed(item, by_values)
    wrong = named_wrong(item)
    co, mx, my = by_laws
    need(options[wrong["coefficient-not-divided"]] == (a**c, mx, my), "coefficient-not-divided")
    need(
        options[wrong["exponents-added-when-dividing"]]
        == (co, int((b - 1) * c + 1), int((e - 1) * c + e)),
        "exponents-added-when-dividing",
    )
    need(
        options[wrong["numerator-only"]] == (a**c, int((b - 1) * c), int((e - 1) * c)),
        "numerator-only",
    )

    need(
        not key_alone_agrees_most(options, item["key"]),
        "the key alone agrees most with the other options, so the pattern of the options names it",
    )
    return record(
        "exact",
        f"(({int(a)}x^{int(b - 1)}y^{int(e - 1)})^{int(c)}) "
        f"/ ({int(d)}xy^{int(e)}) = {co}x^{mx}y^{my}",
        ["laws of exponents factor by factor", "evaluation at three exact points"],
    )


# -- q11: a mixture of two fertilizers (spr) -----------------------------------------------------

U11_TASK = "How many kilograms of the 50% fertilizer does the employee use?"
U11_BINDINGS = [
    bound(
        "stem",
        "mixes a fertilizer that is <<low>>% nitrogen by mass with a fertilizer that is <<high>>% "
        "nitrogen by mass to make a fertilizer that is <<target>>% nitrogen by mass",
    ),
    bound(
        "stem",
        "uses <<difference>> kilograms more of the <<high>>% fertilizer than of the "
        "<<low>>% fertilizer",
    ),
    bound("stem", "How many kilograms of the <<high>>% fertilizer does the employee use?"),
]


def check_u11() -> dict[str, Any]:
    item = lu(11)
    low, high, target, difference = inputs(
        item, "low", "high", "target", "difference", task=U11_TASK, bindings=U11_BINDINGS
    )
    # Method 1: the mixture equation gives the ratio, then use the stated difference.
    ratio = (target - low) / (high - target)
    by_algebra = difference * ratio / (ratio - 1)
    weaker = by_algebra - difference
    # Method 2: scan tenths of a kilogram and test both the stated difference and mixture balance.
    scan = [
        Fraction(n, 10)
        for n in range(1, 1001)
        if Fraction(n, 10) - difference >= 0
        and high * Fraction(n, 10) + low * (Fraction(n, 10) - difference)
        == target * (2 * Fraction(n, 10) - difference)
    ]
    need(scan == [by_algebra], f"the scan finds {scan}, the algebra {by_algebra}")
    key = entry_checks(item, [by_algebra])
    wrong = named_wrong(item)
    need(lib.parse(wrong["mass-of-the-other-fertilizer"]) == weaker, "other mass")
    need(lib.parse(wrong["reports-mass-difference"]) == difference, "reports mass difference")
    need(
        lib.parse(wrong["treats-difference-as-weaker-mass"]) == ratio * difference,
        "treats difference as weaker mass",
    )
    return record(
        "exact",
        f"difference {difference} kg, {int(target)}% from {int(low)}% and "
        f"{int(high)}%: {by_algebra} kg",
        ["mixture ratio and stated mass difference", "scan of tenths against mixture balance"],
        key,
    )


# -- q12: the margin of error recovered from a reported interval ---------------------------------

U12_TASK = "Which of the following gives the margin of error and its correct interpretation?"
U12_BINDINGS = [
    bound("stem", "random sample of <<size>> moths"),
    bound(
        "stem",
        "<<level>>% confidence interval for the mean wing length of all moths in the field was "
        "<<lo>> millimeters to <<hi>> millimeters",
    ),
    bound("path", "(<<hi>>-<<lo>>)/2"),
]
MARGIN_CLAIM = re.compile(
    r"The margin of error is (\d+\.\d) millimeters, so (.+) is (likely|plausibly|certain|unlikely) "
    r"within (\d+\.\d) millimeters of (.+)\."
)


def margin_claim(text: str) -> tuple[Fraction, str, str, Fraction, str]:
    """(margin named, what it is said to describe, how sure, distance claimed, from what)."""
    match = MARGIN_CLAIM.fullmatch(text)
    need(match is not None, f"the option {text!r} is not a margin-of-error statement")
    named, subject, sure, distance, origin = match.groups()  # type: ignore[union-attr]
    return Fraction(named), subject, sure, Fraction(distance), origin


def check_u12() -> dict[str, Any]:
    item = lu(12)
    size, level, lo, hi = inputs(
        item, "size", "level", "lo", "hi", task=U12_TASK, bindings=U12_BINDINGS
    )
    stem_sentences(
        item,
        f"In a moth survey, a biologist measured the wing length of each moth in a random sample "
        f"of {int(size)} moths, all taken from one field.",
        f"The {int(level)}% confidence interval for the mean wing length of all moths in the field "
        f"was {bc_items.number_text(lo)} millimeters to {bc_items.number_text(hi)} millimeters.",
    )
    options = item["options"]
    # Method 1: the margin is half the width of the interval; build the whole statement it makes
    # about the mean of all the moths and find the option that is exactly that statement.
    margin = (hi - lo) / 2
    shown = bc_items.number_text(margin)
    expected = (
        f"The margin of error is {shown} millimeters, so the mean wing length of all moths in "
        f"the field is plausibly within {shown} millimeters of the sample mean."
    )
    keyed(item, [k for k, t in options.items() if t == expected])
    # Method 2: read the four statements from their own words and keep the one whose margin sits
    # at the middle of the interval on both sides, for the mean of all the moths of the field.
    middle = (lo + hi) / 2
    read = {k: margin_claim(t) for k, t in options.items()}
    fits = [
        k
        for k, (named, subject, sure, distance, origin) in read.items()
        if named == distance
        and middle - named == lo
        and middle + named == hi
        and subject == "the mean wing length of all moths in the field"
        and sure == "plausibly"
        and origin == "the sample mean"
    ]
    keyed(item, fits)
    # Every claim is validated in all five fields: the margin it names, what it describes, how sure
    # it is, the distance it claims and what that distance is measured from. A wrong option is
    # wrong in exactly the field its note names and agrees with the key in the others.
    wrong = named_wrong(item)
    width = hi - lo
    mean_all = "the mean wing length of all moths in the field"
    second = "the mean wing length of a second random sample of moths from the field"
    each = "the wing length of each moth in the field"
    expected_claims = {
        "width-as-margin": (width, mean_all, "plausibly", width, "the sample mean"),
        "applies-to-a-second-sample": (
            margin,
            second,
            "plausibly",
            margin,
            "the first sample mean",
        ),
        "width-applied-to-each-moth": (width, each, "plausibly", width, "the sample mean"),
    }
    for error, claim in expected_claims.items():
        need(
            read[wrong[error]] == claim,
            f"{error}: option {wrong[error]} reads {read[wrong[error]]}",
        )
    # The two margins are balanced over the options, and the key's reading of the population is
    # shared by a wrong option, so that the phrase alone does not name the key.
    named = sorted(c[0] for c in read.values())
    need(named == sorted([margin, margin, width, width]), f"the margins are not balanced: {named}")
    need(
        [k for k, c in read.items() if c[1] == mean_all and k != item["key"]] != [],
        "no wrong option shares the key's reading of the population",
    )
    need({r[2] for r in read.values()} == {"plausibly"}, "every option is hedged the same way")
    path_is(item, "evaluate")
    path_exprs(item, f"({bc_items.number_text(hi)}-{bc_items.number_text(lo)})/2")
    calc_reads(item, 0, 0.0, margin)
    return record(
        "exact",
        f"{bc_items.number_text(lo)} to {bc_items.number_text(hi)}: margin {margin}, mean {middle}",
        ["half the width of the reported interval", "each printed claim read and eliminated"],
    )


# -- q13: the sum of the inputs of a composite value ---------------------------------------------

U13_TASK = "what is the sum of all possible values of \\(a\\)?"
U13_BINDINGS = [
    bound("stem", r"\(f(x) = <<fm>>x - <<fc>>\)"),
    bound("stem", r"\(g(x) = x^<<gp>> + <<gc>>\)"),
    bound("stem", r"\(g(f(a)) = <<out>>\)"),
]


def check_u13() -> dict[str, Any]:
    item = lu(13)
    fm, fc, gp, gc, out = inputs(
        item, "fm", "fc", "gp", "gc", "out", task=U13_TASK, bindings=U13_BINDINGS
    )
    need(gp == 2, "this check reads a square")
    # Method 1: (fm a - fc)^2 = out - gc, so fm a - fc = +/- the exact root.
    root = exact_root(out - gc)
    solutions = sorted({(fc + root) / fm, (fc - root) / fm})
    by_algebra = sum(solutions, Fraction(0))

    # Method 2: scan halves of whole numbers and evaluate the composite itself.
    def composite(a: Fraction) -> Fraction:
        return (fm * a - fc) ** 2 + gc

    scan = [Fraction(n, 2) for n in range(-200, 201) if composite(Fraction(n, 2)) == out]
    need(scan == solutions, f"the scan finds {scan}, the algebra {solutions}")
    need(sum(scan, Fraction(0)) == by_algebra, "the two methods disagree")
    options = numeric_options(item)
    key_letter(item, options, by_algebra)
    wrong = named_wrong(item)
    square = (out + fc) / fm - gc  # f(g(a)) = out gives a^2 = square: two opposite solutions
    need(square > 0, "the reversed composition must still have two real solutions")
    need(options[wrong["composes-in-the-wrong-order"]] == 0, "composes-in-the-wrong-order")
    need(options[wrong["keeps-only-the-positive-case"]] == max(solutions), "positive case")
    need(options[wrong["reports-the-inner-value"]] == root, "inner value")
    return record(
        "exact",
        f"g(f(a)) = {int(out)} at a = {solutions[0]} and {solutions[1]}, sum {by_algebra}",
        ["both cases of the square, solved exactly", "scan of half-integers on the composite"],
    )


# -- q14: the sine of an angle in a figure with a point on a leg (geometry figure) --------------

U14_TASK = r"What is the sine of angle \(DAC\)?"
U14_BINDINGS = [
    bound("figure", "<<ab>>", "segments.ab.label"),
    bound("figure", "<<bd>>", "segments.bd.label"),
    bound("figure", "<<dc>>", "segments.dc.label"),
    bound("figure", "Right triangle ABC with point D on side BC", "title"),
]


def check_u14() -> dict[str, Any]:
    item = lu(14)
    ab, bd, dc = inputs(item, "ab", "bd", "dc", task=U14_TASK, bindings=U14_BINDINGS)
    stem_says(
        item,
        r"triangle \(ABC\) has a right angle at \(B\), and point \(D\) lies on side \(BC\).",
    )
    spec = spec_of(item)
    need(
        sat_figures.check_svg(spec, figure_svg(item)) == [], "the drawn SVG disagrees with its spec"
    )
    corners = corners_of(spec)
    lengths = side_lengths(spec)
    need([lengths["AB"], lengths["BD"], lengths["DC"]] == [ab, bd, dc], "a label is not a length")
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = (corners[c] for c in "ABCD")
    need((ax - bx) * (cx - bx) + (ay - by) * (cy - by) == 0, "angle B is not a right angle")
    need(dy == by and bx < dx < cx, "D is not on side BC between B and C")
    # Method 1: the area of triangle ADC as half its base DC times its height AB, then half the
    # product of the two sides at A and the sine of the angle between them.
    ad = exact_root(ab * ab + bd * bd)
    ac = exact_root(ab * ab + (bd + dc) ** 2)
    by_area = Fraction(2) * (dc * ab / 2) / (ad * ac)
    # Method 2: the cross product of the vectors AD and AC from the drawn coordinates over the
    # product of their lengths.
    vd, vc = (dx - ax, dy - ay), (cx - ax, cy - ay)
    by_cross = abs(vd[0] * vc[1] - vd[1] * vc[0]) / (
        exact_root(vd[0] ** 2 + vd[1] ** 2) * exact_root(vc[0] ** 2 + vc[1] ** 2)
    )
    need(by_area == by_cross, f"{by_area} and {by_cross} disagree")
    options = {letter: fraction_option(text) for letter, text in item["options"].items()}
    keyed(item, [k for k, v in options.items() if v == by_area])
    wrong = named_wrong(item)
    sin_bac, cos_bac = (bd + dc) / ac, ab / ac
    sin_bad = bd / ad
    need(options[wrong["difference-of-the-sines"]] == sin_bac - sin_bad, "difference-of-the-sines")
    need(options[wrong["right-angle-assumed-at-d"]] == dc / ac, "right-angle-assumed-at-d")
    need(options[wrong["sine-of-the-whole-angle"]] == sin_bac, "sine-of-the-whole-angle")
    cos_bad = ab / ad
    need(sin_bac * cos_bad - cos_bac * sin_bad == by_area, "the angle-subtraction identity")
    return record(
        "exact",
        f"sin(DAC) = {by_area}, AD = {ad}, AC = {ac}",
        ["area of triangle ADC two ways", "cross product of AD and AC from the coordinates"],
    )


# -- q15: the constants that put two test values on opposite sides of a strict boundary ----------

U15_TASK = "which of the following could be the value of \\(k\\)?"
U15_BINDINGS = [
    bound("stem", r"\(<<coef>>x - k > <<mult>>(x + <<add>>)\)"),
    bound("stem", r"\(x = <<in>>\)"),
    bound("stem", r"\(x = <<out>>\)"),
]


def check_u15() -> dict[str, Any]:
    item = lu(15)
    coef, mult, add, inside, outside = inputs(
        item, "coef", "mult", "add", "in", "out", task=U15_TASK, bindings=U15_BINDINGS
    )
    need(coef - mult == 1, "this check reads the solution set x > k + mult * add")
    stem_says(
        item,
        rf"If \(x = {int(inside)}\) is a solution to the inequality and \(x = {int(outside)}\) is "
        "not a solution",
    )
    options = numeric_options(item)

    # Method 1: the solution set x > k + mult * add solved by hand, then both conditions.
    def by_set(k: Fraction) -> tuple[bool, bool]:
        boundary = k + mult * add
        return inside > boundary, outside > boundary  # (in the set, in the set)

    # Method 2: substitute each value into the inequality itself.
    def by_substitution(k: Fraction) -> tuple[bool, bool]:
        return tuple(coef * x - k > mult * (x + add) for x in (inside, outside))  # type: ignore[return-value]

    for k in options.values():
        need(by_set(k) == by_substitution(k), f"the two methods disagree at k = {k}")
    works = [letter for letter, k in options.items() if by_set(k) == (True, False)]
    keyed(item, works)
    wrong = named_wrong(item)
    both = options[wrong["makes-both-values-solutions"]]
    need(by_set(both) == (True, True), "makes-both-values-solutions: both must be solutions")
    edge = options[wrong["includes-the-strict-boundary"]]
    need(
        edge + mult * add == inside and by_set(edge) == (False, False),
        "includes-the-strict-boundary: the boundary must be the test value itself",
    )
    far = options[wrong["makes-neither-value-a-solution"]]
    need(
        by_set(far) == (False, False) and far + mult * add > inside,
        "makes-neither-value-a-solution: the boundary must lie beyond the test value",
    )
    lo, hi = outside - mult * add, inside - mult * add  # -5 <= k < -3
    key_value = options[item["key"]]
    need(lo <= key_value < hi, "the key must lie in the half-open range of the constant")
    return record(
        "exact",
        f"x > k + {int(mult * add)}: {lo} <= k < {hi}, k = {key_value}",
        ["solution set x > k + 8 solved by hand", "each value substituted in the inequality"],
    )


# -- q16: the product of all solutions of an absolute value equation (graph calculator) ----------

U16_TASK = "What is the product of all real solutions to the equation?"
U16_BINDINGS = [
    bound("stem", r"\(\lvert x^<<power>> - <<b>>x \rvert = <<c>>\)"),
    bound("path", "abs(x^<<power>>-<<b>>*x)"),
    bound("path", "<<c>>"),
]


def real_roots_numeric(function: Any, low: float, high: float, steps: int = 4000) -> list[float]:
    """Every sign change of `function` on [low, high], refined by bisection."""
    roots = []
    xs = [low + (high - low) * i / steps for i in range(steps + 1)]
    for left, right in zip(xs, xs[1:], strict=False):
        fl, fr = function(left), function(right)
        if fl == 0:
            roots.append(left)
        elif fl * fr < 0:
            for _ in range(80):
                mid = (left + right) / 2
                if function(left) * function(mid) <= 0:
                    right = mid
                else:
                    left = mid
            roots.append((left + right) / 2)
    return roots


def check_u16() -> dict[str, Any]:
    item = lu(16)
    power, b, c = inputs(item, "power", "b", "c", task=U16_TASK, bindings=U16_BINDINGS)
    need(power == 2, "this check reads a quadratic")
    # Method 1: the two cases, each solved from its own constant term (a product of roots), after
    # checking that every case has two different real roots and that the cases share none.
    upper = b * b + 4 * c  # x^2 - b x - c = 0: discriminant, roots real, product -c
    lower = b * b - 4 * c  # x^2 - b x + c = 0: discriminant, roots real, product c
    need(upper > 0 and lower > 0, "each case must have two different real roots")
    need(c != 0, "the cases would share the root 0")
    by_cases = (-c) * c
    # Method 2: find every solution of |x^2 - b x| = c numerically on a wide interval and multiply.
    curve = bc_calc_expr.compile_expr(item["calculator_path"][0]["expr"])
    level = bc_calc_expr.compile_expr(item["calculator_path"][1]["expr"])
    roots = real_roots_numeric(lambda x: curve(x) - level(x), -30.0, 30.0)
    need(len(roots) == 4, f"the numeric search finds {len(roots)} solutions, not four")
    product = 1.0
    for r in roots:
        product *= r
    need(abs(product - float(by_cases)) < 1e-6, f"the product is {product}, not {by_cases}")
    options = numeric_options(item)
    key_letter(item, options, by_cases)
    wrong = named_wrong(item)
    need(options[wrong["first-case-only"]] == -c, "first-case-only")
    need(options[wrong["second-case-only"]] == c, "second-case-only")
    need(options[wrong["both-products-positive"]] == c * c, "both-products-positive")
    # The calculator path: the W first, then the line and the four crossings, with the product.
    path_is(item, "plot", "plot")
    path_exprs(item, f"abs(x^2-{int(b)}*x)", f"{int(c)}")
    peak = float(b) / 2
    need(abs(curve(0.0)) < 1e-12 and abs(curve(float(b))) < 1e-12, "the W must touch 0 at 0 and b")
    need(abs(curve(peak) - float(b * b / 4)) < 1e-9, "the W's peak is not at b/2")
    window = WINDOW.search(str(item["calculator_path"][0]["reads"]))
    need(window is not None, "the first readout sets no window")
    need(
        str(item["calculator_path"][0]["reads"])
        == "with the window set to x from {} to {} and y from {} to {}, a W-shaped curve that "
        "touches y = 0 at x = 0 and x = {} and has a peak at ({}, {})".format(
            *window.groups(),  # type: ignore[union-attr]
            int(b),
            int(peak),
            int(b * b / 4),
        ),
        "the first readout is not the W, its two touching points and its peak",
    )
    ordered = sorted(roots)
    listed = ", ".join(tidy(r) for r in ordered[:-1]) + f" and {tidy(ordered[-1])}"
    need(
        str(item["calculator_path"][1]["reads"])
        == f"in the same window, the line y = {int(c)} crosses the curve at four points, with x "
        f"about {listed}; their product is about {by_cases}",
        "the second readout is not the line, its four crossings and their approximate product",
    )
    # The readout's product is approximate (it multiplies rounded readings); the exact product is
    # the one the two quadratics give.
    rounded = math.prod(float(tidy(r)) for r in ordered)
    need(
        abs(rounded - float(by_cases)) < 0.05 and rounded != float(by_cases), "approximate product"
    )
    window_shows(
        item,
        1,
        [(0.0, 0.0), (float(b), 0.0), (peak, float(b * b / 4)), *[(r, float(c)) for r in roots]],
    )
    return record(
        "exact",
        f"|x^2 - {int(b)}x| = {int(c)}: case products {-c} and {c}, total {by_cases}",
        [
            "product of the roots of each case, from its constant",
            "numeric root search on the graph",
        ],
    )


# -- q17: infinitely many solutions ---------------------------------------------------------------

U17_TASK = r"what is the value of \(b - a\)?"
U17_BINDINGS = [bound("stem", r"\(a(<<p>>x - <<q>>) + <<r>> = (b + <<t>>)x + b\)")]


def check_u17() -> dict[str, Any]:
    item = lu(17)
    p, q, r, t = inputs(item, "p", "q", "r", "t", task=U17_TASK, bindings=U17_BINDINGS)
    stem_says(item, "If the equation has infinitely many solutions")
    # Method 1: equal coefficients of x and equal constants.
    a_value = (r + t) / (p + q)
    b_value = -q * a_value + r
    need(p * a_value == b_value + t, "coefficient constraint")
    by_coefficients = b_value - a_value
    # Method 2: scan whole constants and keep the pairs for which the two sides agree at three
    # different values of x (a line that agrees at two points is the same line).
    pairs = [
        (Fraction(a), Fraction(b))
        for a in range(-60, 61)
        for b in range(-200, 201)
        if all(a * (p * x - q) + r == (b + t) * x + b for x in (0, 1, 2))
    ]
    need(pairs == [(a_value, b_value)], f"the scan finds {pairs}")
    options = numeric_options(item)
    # Method 2 goes on to the quantity asked: the difference of the scanned pair, and the option
    # that shows it, chosen without the value method 1 computed.
    scanned = pairs[0][1] - pairs[0][0]
    keyed(item, [letter for letter, value in options.items() if value == scanned])
    key_letter(item, options, by_coefficients)
    wrong = named_wrong(item)
    need(options[wrong["reports-b"]] == b_value, "reports-b")
    need(options[wrong["adds-instead-of-subtracting"]] == b_value + a_value, "adds-instead")
    need(options[wrong["subtracts-in-the-wrong-order"]] == a_value - b_value, "wrong-order")
    return record(
        "exact",
        f"3a = b + {t}, -{q}a + {r} = b: a = {a_value}, b = {b_value}, b - a = {by_coefficients}",
        ["coefficient and constant matching", "scan of pairs of constants, three points tested"],
    )


# -- q18: the missing exponent inside a radical (spr) -------------------------------------------

U18_TASK = "What is the value of \\(k\\)?"
U18_BINDINGS = [
    bound(
        "stem",
        r"\(\frac{\sqrt[<<index>>]{x^k}\,\sqrt[<<inner>>]{x^{<<inner_power>>k-<<inner_offset>>}}}{\sqrt{x}}\)",
    ),
    bound("stem", r"\(\sqrt[<<root>>]{x^<<root_power>>}\)"),
]


def check_u18() -> dict[str, Any]:
    item = lu(18)
    index, inner, inner_power, inner_offset, root, root_power = inputs(
        item,
        "index",
        "inner",
        "inner_power",
        "inner_offset",
        "root",
        "root_power",
        task=U18_TASK,
        bindings=U18_BINDINGS,
    )
    stem_says(
        item,
        r"For all positive values of \(x\), ",
        rf") is equivalent to \(\sqrt[{int(root)}]{{x^{int(root_power)}}}\). What is the value",
    )
    # Method 1: every radical as a rational power; equal exponents give a linear equation in k.
    by_exponents = (root_power / root + inner_offset / inner + Fraction(1, 2)) / (
        Fraction(1, index) + inner_power / inner
    )

    # Method 2: the radicals themselves, in floating point at two different positive values of x;
    # the k that makes both sides agree is found by bisection (the left side grows with k).
    def left(x: float, k: float) -> float:
        return (
            (x**k) ** (1 / float(index))
            * (x ** (float(inner_power) * k - float(inner_offset))) ** (1 / float(inner))
            / (x**0.5)
        )

    def right(x: float) -> float:
        return (x ** float(root_power)) ** (1 / float(root))

    found = []
    for x in (3.0, 7.0):
        lo, hi = -60.0, 60.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if left(x, mid) < right(x):
                lo = mid
            else:
                hi = mid
        found.append((lo + hi) / 2)
    need(abs(found[0] - found[1]) < 1e-9, f"the radicals give k = {found[0]} at 3, {found[1]} at 7")
    by_radicals = Fraction(found[0]).limit_denominator(1000)
    need(by_exponents == by_radicals, f"{by_exponents} and {by_radicals} disagree")
    key = entry_checks(item, [by_exponents])
    wrong = named_wrong(item)
    half = Fraction(1, 2)
    need(
        lib.parse(wrong["multiplies-by-the-denominator"])
        == (root_power / root + inner_offset / inner - half)
        / (Fraction(1, index) + inner_power / inner),
        "multiplies-by-the-denominator",
    )
    need(
        lib.parse(wrong["drops-the-cube-root-factor"]) == index * (root_power / root + half),
        "drops-the-cube-root-factor",
    )
    need(
        lib.parse(wrong["inverts-the-right-exponent"])
        == (root / root_power + inner_offset / inner + half)
        / (Fraction(1, index) + inner_power / inner),
        "inverts-the-right-exponent",
    )
    return record(
        "exact",
        f"k/{int(index)} + ({inner_power}k - {inner_offset})/{inner} - 1/2 "
        f"= {root_power}/{root}: k = {by_exponents}",
        ["rational exponents equated", "the radicals evaluated at two values of x"],
        key,
    )


# -- q19: what a survey design supports (structural) --------------------------------------------

U19_TASK = "Which of the following conclusions is best supported by the survey?"
U19_BINDINGS = [
    bound("stem", "randomly selected <<n>> of its teachers for a survey about a scheduling app"),
    bound(
        "stem", "Of the <<n>> teachers, <<users>> had chosen to use the app and <<others>> had not"
    ),
]


def design_of(stem: str) -> dict[str, Any]:
    """What the stem says about the design and the result, read from its words."""
    return {
        "selected_at_random": "randomly selected" in stem,
        "assigned_at_random": "randomly assigned" in stem,
        "chose_for_themselves": "had chosen to use the app" in stem,
        "direction": "lower"
        if "had a lower mean weekly planning time than" in stem
        else "higher"
        if "had a higher mean weekly planning time than" in stem
        else None,
        "beyond_chance": "sampling variability in the difference would typically explain" in stem,
    }


SECOND_CLAUSES = {
    "the survey does not show that the app is the reason": "no-cause",
    "the survey shows that the app is the reason": "cause",
    "the survey says nothing about the other teachers in the district": "nothing-about-others",
}
REASONS = {
    "the surveyed teachers were selected at random": "random-selection",
    "the teachers chose whether to use the app": "self-chosen",
}
FIRST_CLAUSES = [
    (
        re.compile(r"The app probably reduces weekly planning time for teachers in the district"),
        lambda m: ("district", "lower", True),
    ),
    (
        re.compile(
            r"(Teachers in the district who use the app|The teachers who were surveyed and use "
            r"the app) probably have a (lower|higher) mean weekly planning time than those who "
            r"do not"
        ),
        lambda m: (
            "district" if m.group(1).startswith("Teachers") else "surveyed",
            m.group(2),
            False,
        ),
    ),
    (
        re.compile(
            r"Teachers in the district who use the app and those who do not probably have the "
            r"same mean weekly planning time"
        ),
        lambda m: ("district", "same", False),
    ),
]


def claim_read(text: str) -> dict[str, Any]:
    """What an option claims, read clause by clause from its own words (not from the design): the
    main clause (who it covers, the direction, whether it asserts cause) and the second clause,
    which must be one of the known forms, so that an unknown second clause fails here."""
    split = re.fullmatch(r"(.+?)(?:, (but|because) (.+))?\.", text)
    need(split is not None, f"the option {text!r} is not a main clause and an optional second one")
    first, joiner, rest = split.groups()  # type: ignore[union-attr]
    parsed = None
    for pattern, read in FIRST_CLAUSES:
        found = pattern.fullmatch(first)
        if found:
            parsed = read(found)
    need(parsed is not None, f"the main clause {first!r} is not one this check reads")
    covers, direction, cause_in_main = parsed  # type: ignore[misc]
    second = reason = None
    if joiner == "but":
        second = SECOND_CLAUSES.get(rest)
        need(second is not None, f"the second clause {rest!r} is not one this check reads")
    if joiner == "because":
        reason = REASONS.get(rest)
        need(reason is not None, f"the reason {rest!r} is not one this check reads")
    return {
        "covers": covers,
        "direction": direction,
        "claims_cause": cause_in_main or second == "cause",
        "denies_wider": second == "nothing-about-others",
        "second": second,
        "reason": reason,
    }


def eliminated_by(claim: dict[str, Any], design: dict[str, Any]) -> str | None:
    """The first reason the design rules a claim out, or None when it is licensed."""
    if claim["direction"] != design["direction"]:
        return "the result"
    if claim["claims_cause"] and not design["assigned_at_random"]:
        return "cause"
    if design["selected_at_random"] and (claim["denies_wider"] or claim["covers"] != "district"):
        return "scope"
    if not design["selected_at_random"] and claim["covers"] == "district":
        return "scope"
    return None


def check_u19() -> dict[str, Any]:
    item = lu(19)
    n, users, others = inputs(item, "n", "users", "others", task=U19_TASK, bindings=U19_BINDINGS)
    need(users + others == n, "the two groups must be the surveyed teachers")
    stem_sentences(
        item,
        f"A school district randomly selected {int(n)} of its teachers for a survey about a "
        "scheduling app.",
        f"Of the {int(n)} teachers, {int(users)} had chosen to use the app and {int(others)} had "
        "not.",
        "The teachers who used the app had a lower mean weekly planning time than the teachers who "
        "did not.",
        "The estimated difference is larger than the sampling variability in the difference would "
        "typically explain.",
    )
    stem = " ".join(b["text"] for b in item["stem"] if b["type"] == "paragraph")
    design = design_of(stem)
    need(design["selected_at_random"] and not design["assigned_at_random"], "random selection only")
    need(design["chose_for_themselves"], "the teachers must choose for themselves")
    need(design["direction"] == "lower" and design["beyond_chance"], "a lower mean beyond chance")
    # Method 1: build the one statement the design licenses (the district, the stated direction, no
    # cause because nobody was assigned) and find the option that is exactly that statement.
    who = (
        "Teachers in the district who use the app"
        if design["selected_at_random"]
        else "The teachers who were surveyed and use the app"
    )
    reason = (
        ""
        if design["assigned_at_random"]
        else ", but the survey does not show that the app is the reason"
    )
    expected = (
        f"{who} probably have a {design['direction']} mean weekly planning time than those who do "
        f"not{reason}."
    )
    keyed(item, [k for k, t in item["options"].items() if t == expected])
    # Method 2: read each option's claim from its own words and eliminate what the design rules out.
    claims = {k: claim_read(t) for k, t in item["options"].items()}
    why = {k: eliminated_by(c, design) for k, c in claims.items()}
    keyed(item, [k for k, reason_ in why.items() if reason_ is None])
    wrong = named_wrong(item)
    a_claim = claims[wrong["random-selection-implies-cause"]]
    need(a_claim["reason"] == "random-selection", "A does not rest on the random selection")
    c_claim = claims[wrong["random-selection-ignored"]]
    need(c_claim["second"] == "nothing-about-others", "C does not rule out the other teachers")
    d_claim = claims[wrong["choice-reverses-the-result"]]
    need(d_claim["reason"] == "self-chosen", "D does not rest on the teachers' own choice")
    need(why[wrong["random-selection-implies-cause"]] == "cause", "A is not ruled out by cause")
    need(why[wrong["random-selection-ignored"]] == "scope", "C is not ruled out by scope")
    need(why[wrong["choice-reverses-the-result"]] == "the result", "D is not ruled out by result")
    return record(
        "structural",
        "random selection, self-chosen use: a district association, no cause",
        ["the one statement the design licenses, built", "each claim read and ruled out or kept"],
    )


# -- q20: the chord a line cuts from a circle ---------------------------------------------------

U20_TASK = "What is the distance between these two points?"
U20_BINDINGS = [
    bound("stem", r"\(x^<<power>> + y^<<power>> - <<b>>x + <<c>>y = <<rhs>>\)"),
    bound("stem", r"\(<<line_a>>x + <<line_b>>y = <<line_c>>\)"),
]


def check_u20() -> dict[str, Any]:
    item = lu(20)
    power, b, c, rhs, line_a, line_b, line_c = inputs(
        item,
        "power",
        "b",
        "c",
        "rhs",
        "line_a",
        "line_b",
        "line_c",
        task=U20_TASK,
        bindings=U20_BINDINGS,
    )
    need(power == 2, "this check reads a circle")
    stem_says(item, "intersects the circle at two points")
    # Method 1: complete the square, then the Pythagorean theorem for half the chord.
    cx, cy = b / 2, -c / 2
    radius = exact_root(rhs + cx * cx + cy * cy)
    distance = abs(line_a * cx + line_b * cy - line_c) / exact_root(
        line_a * line_a + line_b * line_b
    )
    by_circle = 2 * exact_root(radius * radius - distance * distance)
    # Method 2: substitute the line equation into the circle and measure the two roots.
    # Substitute y=(line_c-line_a*x)/line_b into the circle and solve the resulting quadratic.
    qa = line_b * line_b + line_a * line_a
    qb = -2 * line_a * line_c - b * line_b * line_b - c * line_a * line_b
    qc = line_c * line_c + c * line_b * line_c - rhs * line_b * line_b
    disc = qb * qb - 4 * qa * qc
    root_disc = exact_root(disc)
    hits = sorted(((-qb - root_disc) / (2 * qa), (-qb + root_disc) / (2 * qa)))
    need(len(hits) == 2 and root_disc > 0, f"substitution gives {hits}")
    by_scan = (hits[1] - hits[0]) * exact_root(line_a * line_a + line_b * line_b) / line_b
    need(by_circle == by_scan, f"{by_circle} and {by_scan} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_circle)
    wrong = named_wrong(item)
    need(options[wrong["radius-less-distance"]] == radius - distance, "radius-less-distance")
    need(options[wrong["twice-the-distance"]] == 2 * distance, "twice-the-distance")
    need(options[wrong["diameter-for-chord"]] == 2 * radius, "diameter-for-chord")
    need(distance != 0, "a line through the center would make the diameter the chord")
    return record(
        "exact",
        f"center ({cx}, {cy}), radius {radius}, secant distance {distance}: {by_circle}",
        [
            "complete the square, half chord by Pythagoras",
            "whole x on the line found in the equation",
        ],
    )


# -- q21: the greatest value of a linear expression on a region ---------------------------------

U21_TASK = r"what is the greatest possible value of \(x + 9y\)?"
U21_BINDINGS = [
    bound("stem", r"\(x + <<a>>y \le <<c>>\)"),
    bound("stem", r"\(x - y \ge <<d>>\)"),
    bound("stem", r"\(y \ge <<z>>\)"),
    bound("stem", r"\(x + <<g>>y\)"),
]


def check_u21() -> dict[str, Any]:
    item = lu(21)
    a, c, d, z, g = inputs(item, "a", "c", "d", "z", "g", task=U21_TASK, bindings=U21_BINDINGS)
    f = Fraction(1)
    need(z == 0, "this check reads the region above the x-axis")

    def feasible(x: Fraction, y: Fraction) -> bool:
        return x + a * y <= c and x - y >= d and y >= z

    # Method 1: the corners, where two boundary lines meet, filtered to the feasible ones.
    lines = [(Fraction(1), a, c), (Fraction(1), Fraction(-1), d), (Fraction(0), Fraction(1), z)]
    corners = []
    for i in range(3):
        for j in range(i + 1, 3):
            (p1, q1, r1), (p2, q2, r2) = lines[i], lines[j]
            det = p1 * q2 - p2 * q1
            if det != 0:
                x, y = (r1 * q2 - r2 * q1) / det, (p1 * r2 - p2 * r1) / det
                if feasible(x, y):
                    corners.append((x, y))
    need(len(corners) == 3, f"the region has {len(corners)} corners")
    values = {corner: f * corner[0] + g * corner[1] for corner in corners}
    by_corners = max(values.values())
    # Method 2, written without `feasible`: row by row. For a whole y at or above the floor,
    # x - y >= d gives x >= d + y and x + a y <= c gives x <= c - a y; a row is empty when the
    # bounds cross, and on a row the largest value of f x + g y is at its largest x, c - a y.
    best = None
    for y in range(int(z), 200):
        x_low, x_high = d + y, c - a * y
        if x_low > x_high:
            continue
        value = f * x_high + g * y
        best = value if best is None or value > best else best
    need(best is not None and best == by_corners, f"the rows give {best}, the corners {by_corners}")
    # Independently combine the inequalities: x <= c-a*y and x >= d+y imply
    # (a+1)y <= c-d. Substitution into the objective gives the sharp bound at the crossing.
    y_bound = (c - d) / (a + 1)
    sharp_bound = f * (c - a * y_bound) + g * y_bound
    need(
        y_bound == 4 and sharp_bound == 42 and by_corners == sharp_bound,
        "the combined bound is not sharp",
    )
    need(
        feasible(Fraction(6), Fraction(4)) and f * 6 + g * 4 == sharp_bound,
        "(6, 4) does not attain the bound",
    )
    options = numeric_options(item)
    key_letter(item, options, by_corners)
    wrong = named_wrong(item)
    need(options[wrong["lower-feasible-value"]] == 6, "small-value distractor")
    need(options[wrong["x-axis-corner"]] == 14, "x-axis distractor")
    most = (max(k[0] for k in corners), max(k[1] for k in corners))
    need(not feasible(*most), "the largest x and the largest y together must be infeasible")
    need(options[wrong["combines-largest-x-and-largest-y"]] == 50, "combines")
    return record(
        "exact",
        "corners "
        + ", ".join(f"({int(x)}, {int(y)})" for x, y in sorted(values))
        + f"; greatest value {by_corners}",
        ["corners from pairs of boundary lines", "rows of whole y with their own bounds on x"],
    )


# -- q22: an exponential function from two values -----------------------------------------------

U22_TASK = r"what is the value of \(f(-1)\)?"
U22_BINDINGS = [
    bound("stem", r"\(f(<<x1>>) = <<y1>>\)"),
    bound("stem", r"\(f(<<x2>>) = <<y2>>\)"),
    bound("stem", r"\(f(<<xq>>)\)"),
]


def check_u22() -> dict[str, Any]:
    item = lu(22)
    x1, y1, x2, y2, xq = inputs(
        item, "x1", "y1", "x2", "y2", "xq", task=U22_TASK, bindings=U22_BINDINGS
    )
    need(x2 - x1 == 2, "this check reads two inputs two apart")
    stem_says(item, r"\(f(x) = a \cdot b^x\), where \(a\) and \(b\) are positive constants.")
    # Method 1: b^2 = y2 / y1 with b positive, then a from f(x1), then f(xq).
    base = exact_root(y2 / y1)
    a_value = y1 / base ** int(x1)
    by_ratio = a_value * base ** int(xq)
    # Method 2: scan every positive rational base p/q (p, q up to 12) and keep those for which the
    # two given values hold with one starting value.
    candidates = [
        (Fraction(p, q), y1 / Fraction(p, q) ** int(x1))
        for p in range(1, 13)
        for q in range(1, 13)
        if Fraction(p, q) ** int(x2) * y1 / Fraction(p, q) ** int(x1) == y2
    ]
    need({b for b, _ in candidates} == {base}, f"the scan finds {candidates}")
    by_scan = candidates[0][1] * candidates[0][0] ** int(xq)
    need(by_ratio == by_scan, f"{by_ratio} and {by_scan} disagree")
    options = numeric_options(item)
    key_letter(item, options, by_ratio)
    wrong = named_wrong(item)
    inverted = 1 / base  # the base taken from b^2 = y1 / y2
    need(
        options[wrong["ratio-inverted"]] == (y1 / inverted ** int(x1)) * inverted ** int(xq),
        "ratio-inverted",
    )
    need(options[wrong["treats-the-function-as-even"]] == y1, "treats-the-function-as-even")
    need(options[wrong["reports-the-initial-value"]] == a_value, "reports-the-initial-value")
    return record(
        "exact",
        f"b = {base}, a = {a_value}, f({int(xq)}) = {by_ratio}",
        ["base from the ratio of the two values", "scan of rational bases for both values"],
    )


U_CHECKS = {
    U.format(1): check_u01,
    U.format(2): check_u02,
    U.format(3): check_u03,
    U.format(4): check_u04,
    U.format(5): check_u05,
    U.format(6): check_u06,
    U.format(7): check_u07,
    U.format(8): check_u08,
    U.format(9): check_u09,
    U.format(10): check_u10,
    U.format(11): check_u11,
    U.format(12): check_u12,
    U.format(13): check_u13,
    U.format(14): check_u14,
    U.format(15): check_u15,
    U.format(16): check_u16,
    U.format(17): check_u17,
    U.format(18): check_u18,
    U.format(19): check_u19,
    U.format(20): check_u20,
    U.format(21): check_u21,
    U.format(22): check_u22,
}
CHECKS.update(U_CHECKS)


def records() -> dict[str, dict[str, Any]]:
    """Run every check; the result is the `machine` record of each Math pilot item."""
    return {item: check() for item, check in CHECKS.items()}


def ledger() -> dict[str, Any]:
    """The author-side ledger of the pilot, recomputed: derived fields from the records, the machine
    record of each Math item from the checks above, no solves (sealed solves belong to #370) and no
    editorial events of its own: those, the findings and the solves of an unchanged item are kept
    from the committed file (`sat_drafts.refresh_ledger`), so a refresh never erases them."""
    record = load_yaml(BLUEPRINT)
    items, problems = sat_items.load_form_items(ITEMS.parent, "sat-1")
    need(not problems, f"the records do not load: {problems}")
    duplicates = sat_drafts.duplicate_pairs(ITEMS.parent, sat_items.REGISTRY_PATH)
    rows = sat_drafts.ledger_rows(record, items, ITEMS, records(), AUTHOR, duplicates)
    old = load_yaml(LEDGER) if LEDGER.is_file() else None
    return sat_drafts.refresh_ledger(record, rows, old)


def main(argv: list[str]) -> int:
    try:
        found = records()
        text = yaml.safe_dump(ledger() if "--ledger" in argv else found, sort_keys=False, width=100)
    except CheckFailure as error:
        print(f"machine check failed: {error}", file=sys.stderr)
        return 1
    if "--write" in argv:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {LEDGER}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
