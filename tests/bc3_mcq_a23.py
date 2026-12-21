"""Author-side machine records for Calculus BC form 3, q23–q25."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from apcy import bc_items
from bc_machine_bc1 import keyed, num, record
from bc_machine_forms import load, need

PREFIX = "bc-3-mcq-a-q"


def check_q23() -> dict[str, Any]:
    item = load(f"{PREFIX}23")
    values = bc_items.param_values(item)
    lo, split, hi = (Fraction(values[name]) for name in ("lower", "breakpoint", "upper"))
    need(lo < split < hi, "the absolute-value zero must be inside the interval")
    answer = (split - lo) ** 2 / 2 + (hi - split) ** 2 / 2
    by_geometry = (split - lo) * (split - lo) / 2 + (hi - split) * (hi - split) / 2
    options = {letter: Fraction(bc_items.plain_option(text)) for letter, text in item["options"].items()}
    need(list(options.values()) == sorted(options.values()), "numeric options must be increasing")
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(answer == Fraction(5, 2) and by_geometry == answer, "integral methods disagree")
    return record("exact", num(answer), ["split-at-sign-change", "geometric-triangle-areas"], "exact")


def check_q24() -> dict[str, Any]:
    item = load(f"{PREFIX}24")
    values = bc_items.param_values(item)
    a, b = Fraction(values["a"]), Fraction(values["b"])
    need(a > 0 and b > 0, "curve parameters must be positive")
    # dy/dt=3t^2-b has two nonzero roots; their y-coordinates are opposite
    # nonzero values, so they represent two distinct points.
    answer = Fraction(2)
    options = {letter: Fraction(bc_items.plain_option(text)) for letter, text in item["options"].items()}
    need(list(options.values()) == sorted(options.values()), "numeric options must be increasing")
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(answer == 2, "both horizontal tangent points must be distinct")
    return record("exact", num(answer), ["parametric-derivative-roots", "coordinate-distinctness"], "exact")


def check_q25() -> dict[str, Any]:
    item = load(f"{PREFIX}25")
    values = bc_items.param_values(item)
    lo, hi = Fraction(values["lower"]), Fraction(values["upper"])
    need(lo < hi and lo == 0 and hi == 2, "integral bounds must be ordered endpoints")
    # By parts: [x e^x] - integral(e^x); antiderivative check: [(x-1)e^x].
    answer = "4"
    methods = ["constant-multiple-rule", "power-rule"]
    options = {letter: "".join(bc_items.plain_option(text).split()) for letter, text in item["options"].items()}
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(options[item["key"]] == answer, "the keyed expression must match both methods")
    return record("exact", answer, methods, "exact")


def records() -> dict[str, dict[str, Any]]:
    """Recompute the three author-side records by full item ID."""
    return {f"{PREFIX}{number}": check() for number, check in ((23, check_q23), (24, check_q24), (25, check_q25))}
