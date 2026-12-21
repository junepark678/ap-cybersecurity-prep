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

import re
import sys
from fractions import Fraction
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

Q16_TASK = r"What is the value of \(g(4)\)?"
Q16_BINDINGS = [
    bound("stem", r"\(f(x) = <<f_slope>>x - <<f_const>>\)"),
    bound("stem", r"\(g(f(x)) = <<h_slope>>x + <<h_const>>\)"),
    bound("stem", r"\(g(<<input>>)\)"),
]


def check_q16() -> dict[str, Any]:
    item = load("sat-1-m1-q16")
    f_slope, f_const, h_slope, h_const, target = inputs(
        item,
        "f_slope",
        "f_const",
        "h_slope",
        "h_const",
        "input",
        task=Q16_TASK,
        bindings=Q16_BINDINGS,
    )
    # Method 1: find the input x that f sends to the target, then evaluate the composite there.
    x = (target + f_const) / f_slope
    by_inverse = h_slope * x + h_const
    # Method 2: write g(u) = a u + b from g(f(x)) = h_slope x + h_const, then evaluate g(target).
    a = h_slope / f_slope
    b = h_const + a * f_const
    by_formula = a * target + b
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
        options[wrong["sign-slip-solving-inner"]] == h_slope * sign_slip + h_const,
        "sign-slip-solving-inner is not the slipped inverse",
    )
    need(
        options[wrong["evaluates-f-not-g"]] == f_slope * target - f_const,
        "evaluates-f-not-g is not f at the input",
    )
    need(
        options[wrong["plugs-into-composite"]] == h_slope * target + h_const,
        "plugs-into-composite is not the composite at the input",
    )
    return record(
        "exact",
        f"f(x) = {int(target)} at x = {x}, g({int(target)}) = {by_inverse}",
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
    step = item["calculator_path"][1]
    need(
        step["expr"] == f"{int(slope)}*{float(mean_x):g}+{int(intercept)}",
        "the second calculator step is not the key evaluated at the mean week",
    )
    calc_reads(item, 1, 0.0, mean_y)
    path_is(item, "evaluate", "evaluate")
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
    "Which of the following is the most appropriate conclusion about the mean trip time for all "
    "riders, using the full margin of error?"
)
L12_BINDINGS = [
    bound("stem", "<<n>> riders"),
    bound("stem", "<<mean>> minutes"),
    bound("stem", "<<margin>> minutes at a <<conf>>% confidence level"),
    bound("path", "<<mean>>-<<margin>>"),
    bound("path", "<<mean>>+<<margin>>"),
]
L12_INTERVAL = re.compile(
    r"The mean trip time for all riders is plausibly between (\d+) minutes and (\d+) minutes\."
)
L12_EXACT = re.compile(r"The mean trip time for all riders is exactly (\d+) minutes\.")
L12_EACH = re.compile(r"Every rider's trip took between (\d+) minutes and (\d+) minutes\.")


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
    bound("figure", "Right triangle ABC with two labelled sides", "title"),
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
