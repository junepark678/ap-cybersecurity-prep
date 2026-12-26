r"""Variants for Calculus BC, ``bc-u5-optimization``.

``t1`` mixes typed numbers and choices of the function to optimize. Easy: a pen against a wall;
two numbers with a given sum; the area function of one of four pens. Medium: an open box cut from
a sheet; a rectangle under a parabola; the material of one of four boxes; the revenue of one of
four price rules. Hard: the cheapest box with two prices of material; the squared distance for one
of four points and curves.

In each choice form two things vary among the options (a wall or none and one divider or two;
the top or none and which price goes with which face; which axis the point is on and its sign), so
two wrong options are one slip from the scene asked, and each option is the key as often as the
others.

``draw`` starts from the answer. ``solve`` reads the printed scene, writes down the quantity of
that scene by itself and finds where it is greatest or least by numbers, or compares the printed
functions with it at sample points.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, match, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import asked
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import settled

SKILL = "bc-u5-optimization"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

VALUE = "critical-not-value"
CONSTRAINT = "constraint"

# -- the scenes ---------------------------------------------------------------

WALL = (
    r"A rectangular pen is built against a long straight wall, with no fence along the wall. "
    r"There are {} meters of fence for the other three sides."
)
WALL_AREA = "What is the greatest possible area of the pen, in square meters?"
WALL_SIDE = "What length of the side parallel to the wall, in meters, gives the greatest area?"
NUMBERS = r"Two positive numbers \(x\) and \(y\) have a sum of {}."
PRODUCT = r"What is the greatest possible value of \({}\)?"
WHICH_X = r"What value of \(x\) makes \({}\) greatest?"
# (against a wall, number of dividers)
PENS = {
    (False, 1): (
        r"A rectangular pen is fenced on all four sides and divided into two parts by one more "
        r"fence, using {} meters in all. The divider and the two sides beside it have length "
        r"\(x\)."
    ),
    (True, 1): (
        r"A rectangular pen against a wall is fenced on three sides and divided into two parts "
        r"by one more fence, using {} meters in all. The divider and the two sides that meet the "
        r"wall have length \(x\)."
    ),
    (False, 2): (
        r"A rectangular pen is fenced on all four sides and divided into three parts by two more "
        r"fences, using {} meters in all. The two dividers and the two sides beside them have "
        r"length \(x\)."
    ),
    (True, 2): (
        r"A rectangular pen against a wall is fenced on three sides and divided into three parts "
        r"by two more fences, using {} meters in all. The two dividers and the two sides that "
        r"meet the wall have length \(x\)."
    ),
}
AREA_OF = r"Which function gives the area of the pen in terms of \(x\)?"
SHEET = (
    r"Squares of side \(x\) are cut from the corners of a {} cm by {} cm sheet of metal, and the "
    r"sides are folded up to make a box without a top."
)
BOX_VOLUME = "What is the greatest possible volume of the box, in cubic centimeters?"
BOX_CUT = r"What value of \(x\) gives the greatest volume?"
UNDER = (
    r"A rectangle has its lower corners on the \(x\)-axis and its upper corners on the parabola "
    r"\(y = {}\)."
)
RECT_AREA = "What is the greatest possible area of the rectangle?"
BOX = (
    r"A box with a square base of side \(x\) centimeters holds {} cubic centimeters. It {}. "
    r"Material for the bottom{} costs {} per square centimeter, and material for the sides "
    r"costs {} per square centimeter."
)
COST_OF = r"Which function gives the cost of the material, in cents, in terms of \(x\)?"
PRICE = (
    r"A theater sells {} tickets when a ticket costs {} dollars. {} "
    r"Let \(x\) be the {}."
)
REVENUE_OF = r"Which function gives the money taken in, in dollars, in terms of \(x\)?"
CHEAP = (
    r"A box with a square base and no top holds {} cubic meters. The base costs {} per "
    r"square meter and the sides cost {} per square meter."
)
CHEAP_SIDE = "What side length of the base, in meters, gives the least cost?"
CHEAP_COST = "What is the least possible cost of the box, in dollars?"
NEAR = r"A point moves on the graph of \(y = {}\). Let \(x\) be its first coordinate."
DISTANCE_OF = (
    r"Which function gives the square of the distance from the point to \(({}, {})\) in terms "
    r"of \(x\)?"
)


# -- easy -------------------------------------------------------------------


def _e_wall(rng: Random) -> Draft:
    side = rng.randint(5, 90)
    fence = 4 * side
    area = 2 * side * side
    ask_area = rng.random() < 0.5
    if ask_area:
        key, question = area, WALL_AREA
        slips = [
            (2 * side, "This is the side along the wall. The question asks for the area.", VALUE),
            (side, "This is the side that meets the wall. The question asks for the area.", VALUE),
            (side * side, "This takes a square, but the wall saves one side of fence.", CONSTRAINT),
            (
                Fraction(fence * fence, 9),
                "This gives all three sides the same length. The side along the wall should be "
                "longer.",
                CONSTRAINT,
            ),
        ]
    else:
        key, question = 2 * side, WALL_SIDE
        slips = [
            (side, "This is a side that meets the wall, not the side parallel to it.", VALUE),
            (area, "This is the area, not the length of a side.", VALUE),
            (Fraction(fence, 3), "The three sides are not equal.", CONSTRAINT),
            (Fraction(fence, 4), "This treats all four sides as fenced.", CONSTRAINT),
        ]
    return number(
        [WALL.format(fence), question],
        key,
        slips,
        work(
            rf"With \(x\) for each side that meets the wall, the area is "
            rf"\(x({fence} - 2x)\).",
            rf"A'(x) = {fence} - 4x = 0 \text{{ at }} x = {side}",
        ),
        identity=f"wall {ask_area}",
    )


def _e_numbers(rng: Random) -> Draft:
    a, b = rng.choice(((2, 1), (3, 1), (1, 2), (1, 3), (2, 2), (3, 2), (2, 3)))
    part = rng.randint(2, 9)
    total = (a + b) * part
    x, y = a * part, b * part
    greatest = x**a * y**b
    ask_value = rng.random() < 0.5
    if greatest > (4000 if ask_value else 40000):
        raise Reject("too large to work by hand")
    product = mathwrite.power("x", a) + mathwrite.power("y", b)
    if ask_value:
        key, question = greatest, PRODUCT.format(product)
        slips = [
            (x, r"This is \(x\). The question asks for the value of the product.", VALUE),
            (
                Fraction(total, 2) ** (a + b),
                r"This takes \(x\) and \(y\) as half of the sum each.",
                CONSTRAINT,
            ),
            (x**b * y**a, "This gives each number the other one's power.", CONSTRAINT),
        ]
    else:
        key, question = x, WHICH_X.format(product)
        slips = [
            (y, r"This is \(y\). The question asks for \(x\).", VALUE),
            (
                Fraction(total, 2),
                r"Half of the sum makes \(xy\) greatest, not this product.",
                CONSTRAINT,
            ),
            (greatest, "This is the greatest value of the product, not \\(x\\).", VALUE),
        ]
    return number(
        [NUMBERS.format(total), question],
        key,
        slips,
        work(
            rf"Write \(y = {total} - x\) and use the product rule. Take out the common factors, "
            "which are positive. The rest is 0 at the best \\(x\\).",
            rf"{mathwrite.term(a, f'{total} - x')} - {mathwrite.term(b, 'x')} = 0 "
            rf"\text{{ gives }} x = {x}",
        ),
        identity=f"numbers {a} {b} {ask_value}",
    )


def _e_pens(rng: Random) -> Draft:
    fence = 12 * rng.randint(3, 40)
    shown = {
        (False, 1): rf"\(\frac{{x({fence} - 3x)}}{{2}}\)",
        (True, 1): rf"\(x({fence} - 3x)\)",
        (False, 2): rf"\(\frac{{x({fence} - 4x)}}{{2}}\)",
        (True, 2): rf"\(x({fence} - 4x)\)",
    }
    wall, dividers = asked = rng.choice(sorted(shown))
    other = {
        (False, 1): "with all four sides fenced and one divider",
        (True, 1): "against a wall with one divider",
        (False, 2): "with all four sides fenced and two dividers",
        (True, 2): "against a wall with two dividers",
    }
    rows = [(shown[asked], "Its other side is what the fence leaves over.", None)]
    rows += [
        (shown[case], rf"This is the area of a pen {other[case]}.", CONSTRAINT)
        for case in shown
        if case != asked
    ]
    left = rf"{fence} - {2 + dividers}x"
    remaining = left if wall else rf"\frac{{{left}}}{{2}}"
    across = "one side" if wall else "two sides"
    return four(
        [PENS[asked].format(fence), AREA_OF],
        rows,
        work(
            rf"There are {2 + dividers} fences of length \(x\), and what is left makes "
            f"{across} the other way.",
            rf"\text{{other side}} = {remaining}",
        ),
        identity=f"pens {wall} {dividers}",
    )


# -- medium -----------------------------------------------------------------

# (width, height, best cut) of sheets whose best cut is a simple number, per unit
_SHEETS = ((6, 6, 1), (8, 3, Fraction(2, 3)), (15, 8, Fraction(5, 3)), (8, 5, 1), (16, 10, 2))
_SHEETS += ((24, 9, 2), (21, 16, 3))


def _m_box(rng: Random) -> Draft:
    width, height, cut = rng.choice(_SHEETS)
    # no side over 48 cm, so that the volume can be worked by hand
    size = rng.choice([n for n in (1, 2, 3, 4, 5, 6) if n * width <= 48])
    width, height, cut = width * size, height * size, cut * size
    other = Fraction(width + height, 3) - cut  # the other zero of V'
    volume = cut * (width - 2 * cut) * (height - 2 * cut)
    ask_volume = rng.random() < 0.5
    shape = rf"x({width} - 2x)({height} - 2x)"
    half = Fraction(min(width, height), 2)
    slope = mathwrite.polynomial({2: 12, 1: -4 * (width + height), 0: width * height})
    if ask_volume:
        key, question = volume, BOX_VOLUME
        slips = [
            (cut, r"This is the cut \(x\). The question asks for the volume.", VALUE),
            (
                2 * volume,
                r"This uses \(x(w - x)(h - x)\) for a sheet of sides \(w\) and \(h\). Each side "
                "loses two squares, one at each end.",
                CONSTRAINT,
            ),
            ((width - 2 * cut) * (height - 2 * cut), "The height of the box is missing.", None),
        ]
    else:
        key, question = cut, BOX_CUT
        slips = [
            (volume, "This is the volume, not the cut.", VALUE),
            (
                other,
                r"This is the other zero of \(V'\). Two cuts of that length do not fit on the "
                "shorter side and leave a base.",
                None,
            ),
            (
                2 * cut,
                r"This uses \(x(w - x)(h - x)\) for a sheet of sides \(w\) and \(h\). Each side "
                "loses two squares, one at each end.",
                CONSTRAINT,
            ),
        ]
    return number(
        [SHEET.format(width, height), question],
        key,
        slips,
        work(
            rf"The volume is \(V = {shape}\), for \(0 < x < {mathwrite.number(half)}\). Of the "
            rf"two zeros of \(V'\), only \(x = {mathwrite.number(cut)}\) is in that interval.",
            rf"V'(x) = {slope} = 0 \text{{ at }} x = {mathwrite.number(cut)} \text{{ and }} "
            rf"x = {mathwrite.number(other)}",
            rf"V({mathwrite.number(cut)}) = {mathwrite.number(volume)}",
        ),
        identity=f"box {Fraction(width, height)} {ask_volume}",
    )


def _m_under(rng: Random) -> Draft:
    t = rng.randint(1, 6)
    a = rng.choice((1, 1, 2, 3, 4))
    c = 3 * a * t * t
    printed = rf"{c} - {mathwrite.term(a, 'x^{2}')}"
    key = 4 * a * t**3
    slips = [
        (2 * a * t**3, "This is half: the rectangle reaches both sides of the y-axis.", CONSTRAINT),
        (t, r"This is the best \(x\), not the area.", VALUE),
        (2 * a * t * t, "This is the height of the best rectangle, not its area.", VALUE),
        (2 * t, "This is the width of the best rectangle, not its area.", VALUE),
    ]
    return number(
        [UNDER.format(printed), RECT_AREA],
        key,
        slips,
        work(
            rf"With the right corner at \(x\), the area is \(2x\left({printed}\right)\).",
            rf"A'(x) = {2 * c} - {6 * a}x^{{2}} = 0 \text{{ at }} x = {t}",
        ),
        identity="under",
    )


def _m_material(rng: Random) -> Draft:
    volume = rng.choice((8, 16, 27, 32, 54, 64, 108, 125, 128, 216, 250, 343, 500))
    prices = rng.choice(((1, 2), (1, 3), (2, 3)))
    top, first = rng.choice((True, False)), rng.randrange(2)

    def cost(has_top: bool, which: int) -> str:
        base, sides = prices[which], prices[1 - which]
        return (
            rf"\({mathwrite.term(base * (2 if has_top else 1), 'x^{2}')} + "
            rf"\frac{{{4 * sides * volume}}}{{x}}\)"
        )

    def cents(n: int) -> str:
        return "1 cent" if n == 1 else f"{n} cents"

    def told(has_top: bool, which: int) -> str:
        box = "with a top" if has_top else "without a top"
        return (
            rf"This is for a box {box} with a base at {cents(prices[which])} and sides at "
            rf"{cents(prices[1 - which])}."
        )

    rows = [(cost(top, first), "Area times price for each face.", None)]
    rows += [
        (cost(has_top, which), told(has_top, which), CONSTRAINT)
        for has_top in (True, False)
        for which in (0, 1)
        if (has_top, which) != (top, first)
    ]
    stem = BOX.format(
        volume,
        "has a top" if top else "has no top",
        " and the top" if top else "",
        cents(prices[first]),
        cents(prices[1 - first]),
    )
    base = prices[first] * (2 if top else 1)
    return four(
        [stem, COST_OF],
        rows,
        work(
            rf"The height is \(\frac{{{volume}}}{{x^{{2}}}}\), so the four sides have area "
            rf"\(\frac{{{4 * volume}}}{{x}}\). The area with the base price is "
            rf"\({mathwrite.term(2 if top else 1, 'x^{2}')}\).",
            rf"{mathwrite.term(base, 'x^{2}')} + {prices[1 - first]} \cdot "
            rf"\frac{{{4 * volume}}}{{x}}",
        ),
        identity=f"material {prices} {top} {first}",
    )


def _m_revenue(rng: Random) -> Draft:
    sold = 10 * rng.randint(15, 60)
    price = rng.randint(8, 30)
    step = rng.choice((2, 3, 4, 5))
    raise_, per_dollar = rng.choice((True, False)), rng.choice((True, False))

    def revenue(up: bool, dollar: bool) -> str:
        plus, minus = ("+", "-") if up else ("-", "+")
        if dollar:
            return rf"\(({price} {plus} x)({sold} {minus} {step}x)\)"
        return rf"\(({price} {plus} {step}x)({sold} {minus} x)\)"

    def rule(up: bool, dollar: bool) -> tuple[str, str]:
        verb = "raise" if up else "discount"
        change = "fewer" if up else "more"
        if dollar:
            return (
                rf"Each 1 dollar {verb} means {step} {change} tickets sold.",
                rf"number of dollars of the {verb}",
            )
        return (
            rf"Each {step} dollar {verb} means 1 {change} ticket sold.",
            rf"number of tickets {'lost' if up else 'gained'}",
        )

    def told(up: bool, dollar: bool) -> str:
        price_step, sold_step = ("x", f"{step}x") if dollar else (f"{step}x", "x")
        return (
            rf"Here the price {'rises' if up else 'falls'} by \({price_step}\) dollars and the "
            rf"number sold {'falls' if up else 'rises'} by \({sold_step}\)."
        )

    said, name = rule(raise_, per_dollar)
    rows = [(revenue(raise_, per_dollar), "The new price times the new number sold.", None)]
    rows += [
        (revenue(u, d), told(u, d), CONSTRAINT)
        for u in (True, False)
        for d in (True, False)
        if (u, d) != (raise_, per_dollar)
    ]
    return four(
        [PRICE.format(sold, price, said, name), REVENUE_OF],
        rows,
        work(
            "Money taken in is the price times the number sold.", revenue(raise_, per_dollar)[2:-2]
        ),
        identity=f"revenue {step} {raise_} {per_dollar}",
    )


# -- hard -------------------------------------------------------------------


def _h_cheap(rng: Random) -> Draft:
    def dollars(n: int) -> str:
        return "1 dollar" if n == 1 else f"{n} dollars"

    side = rng.randint(2, 6)
    base = rng.choice((1, 2, 3, 4, 6, 8))
    wall = rng.choice((1, 2, 3, 4, 5))
    volume = Fraction(base * side**3, 2 * wall)
    if volume.denominator != 1 or volume > 600 or base == 2 * wall:
        raise Reject("an awkward volume")
    cost = base * side**2 + Fraction(4 * wall * volume, side)
    ask_cost = rng.random() < 0.5
    height = volume / side**2
    if ask_cost:
        key, question = cost, CHEAP_COST
        slips = [
            (side, "This is the side length, not the cost.", VALUE),
            (base * side**2, "This is the cost of the base alone.", CONSTRAINT),
            (Fraction(4 * wall * volume, side), "This is the cost of the sides alone.", None),
            (
                base * side**2 + Fraction(wall * volume, side),
                "There are four sides.",
                CONSTRAINT,
            ),
        ]
    else:
        key, question = side, CHEAP_SIDE
        slips = [
            (height, "This is the height of the best box, not the side of the base.", VALUE),
            (cost, "This is the least cost, not the side length.", VALUE),
            (side**3, r"This is \(x^{3}\). Take the cube root.", None),
        ]
    return number(
        [CHEAP.format(volume, dollars(base), dollars(wall)), question],
        key,
        slips,
        work(
            rf"With base side \(x\) the height is \(\frac{{{volume}}}{{x^{{2}}}}\), so the cost is "
            rf"\({mathwrite.term(base, 'x^{2}')} + \frac{{{4 * wall * volume}}}{{x}}\).",
            rf"C'(x) = {2 * base}x - \frac{{{4 * wall * volume}}}{{x^{{2}}}} = 0 "
            rf"\text{{ at }} x = {side}",
        ),
        identity=f"cheap {base} {wall} {ask_cost}",
    )


# curve: (as printed, its square as printed)
_CURVES = {
    "root": (r"\sqrt{x}", "x"),
    "square": ("x^{2}", "x^{4}"),
    "cube": ("x^{3}", "x^{6}"),
    "over": (r"\frac{1}{x}", r"\frac{1}{x^{2}}"),
    "exp": ("e^{x}", "e^{2x}"),
}


def _h_point(rng: Random) -> Draft:
    a = rng.randint(2, 12)
    name = rng.choice(sorted(_CURVES))
    curve, squared = _CURVES[name]
    on_x, sign = rng.choice((True, False)), rng.choice((1, -1))

    def square(across: bool, side: int) -> str:
        step = "-" if side > 0 else "+"
        if across:
            return rf"\((x {step} {a})^{{2}} + {squared}\)"
        return rf"\(x^{{2}} + \left({curve} {step} {a}\right)^{{2}}\)"

    point = (sign * a, 0) if on_x else (0, sign * a)

    def at(across: bool, side: int) -> str:
        where = (side * a, 0) if across else (0, side * a)
        return rf"This is for the point \(({where[0]}, {where[1]})\)."

    rows = [(square(on_x, sign), "The squares of the two differences, added.", None)]
    rows += [
        (square(across, side), at(across, side), CONSTRAINT)
        for across in (True, False)
        for side in (1, -1)
        if (across, side) != (on_x, sign)
    ]
    return four(
        [NEAR.format(curve), DISTANCE_OF.format(*point)],
        rows,
        work(
            rf"The point is \(\left(x, {curve}\right)\). Take \({point[0]}\) from its first "
            rf"coordinate and \({point[1]}\) from its second, and add the squares.",
            square(on_x, sign)[2:-2],
        ),
        identity=f"point {name} {on_x} {sign}",
    )


_T1 = {
    "easy": (_e_wall, _e_numbers, _e_pens),
    "medium": (_m_box, _m_under, _m_material, _m_revenue),
    "hard": (_h_cheap, _h_point),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_N = r"(\d+)"


def _best(quantity, low, high, greatest: bool = True) -> tuple:
    """(x, value) where ``quantity`` is greatest or least between ``low`` and ``high``, by
    narrowing around the best of many samples."""
    low, high = mpmath.mpf(low), mpmath.mpf(high)
    pick = max if greatest else min
    for _ in range(12):
        step = (high - low) / 40
        x = pick((low + step * i for i in range(1, 40)), key=quantity)
        low, high = x - step, x + step
    return x, quantity(x)


def _rounded(value) -> Fraction:
    return Fraction(settled(value * 3000), 3000)


def _matching(q: Printed, truth) -> list[str]:
    points = [mpmath.mpf(n) for n in ("1.3", "2.7", "4.9", "7.1")]
    found = []
    for identifier, content in q.options:
        (tex,) = formulas(content)
        expr = mathread.read_expr(tex)
        if all(abs(expr(x=x) - truth(x)) < mpmath.mpf("1e-9") for x in points):
            found.append(identifier)
    return found


def _wall(q: Printed, stem: str, last: str):
    fence = int(match(_scene(WALL, _N), stem)[1])
    x, area = _best(lambda x: x * (fence - 2 * x), 0, fence / 2)
    if last == plain_text([{"type": "paragraph", "text": WALL_AREA}]):
        return _rounded(area)
    match(_scene(WALL_SIDE), last)
    return _rounded(fence - 2 * x)


def _scene(template: str, *parts) -> str:
    """The printed form of a wording, with a pattern at each blank."""
    text = plain_text([{"type": "paragraph", "text": template.replace("{}", "\0")}])
    pieces = text.split("\0")
    pattern = re.escape(pieces[0])
    for part, piece in zip(parts, pieces[1:]):
        pattern += part + re.escape(piece)
    return pattern


def solve(q: Printed):
    stem, last = plain_text(q.stem[:-1]), plain_text([q.stem[-1]])

    def asked(wording: str) -> bool:
        return last == plain_text([{"type": "paragraph", "text": wording}])

    if asked(WALL_AREA) or asked(WALL_SIDE):
        return _wall(q, stem, last)
    product = r"(x(?:\^\{\d\})?y(?:\^\{\d\})?)"
    if found := re.fullmatch(_scene(PRODUCT, product), last) or re.fullmatch(
        _scene(WHICH_X, product), last
    ):
        total = int(match(_scene(NUMBERS, _N), stem)[1])
        a, b = (int(n or 1) for n in match(r"x(?:\^\{(\d)\})?y(?:\^\{(\d)\})?", found[1]).groups())
        x, value = _best(lambda x: x**a * (total - x) ** b, 0, total)
        return _rounded(value if last.startswith("What is the greatest") else x)
    if asked(AREA_OF):
        for (wall, dividers), wording in PENS.items():
            found = re.fullmatch(_scene(wording, _N), stem)
            if found:
                fence = int(found[1])
                lengths = 2 + dividers
                others = 1 if wall else 2
                return _matching(q, lambda x: x * (fence - lengths * x) / others)
        raise ValueError(f"another pen: {stem!r}")
    if asked(BOX_VOLUME) or asked(BOX_CUT):
        width, height = (int(v) for v in match(_scene(SHEET, _N, _N), stem).groups())
        x, value = _best(
            lambda x: x * (width - 2 * x) * (height - 2 * x), 0, mpmath.mpf(min(width, height)) / 2
        )
        return _rounded(value if asked(BOX_VOLUME) else x)
    if asked(RECT_AREA):
        curve = mathread.read_expr(match(_scene(UNDER, _TEX), stem)[1])
        _, value = _best(lambda x: 2 * x * curve(x=x), 0, 40)
        return _rounded(value)
    if asked(COST_OF):
        price = "(1 cent|[23] cents)"
        found = match(
            _scene(BOX, _N, "(has a top|has no top)", "( and the top)?", price, price),
            stem,
        )
        volume, top = int(found[1]), found[2] == "has a top"
        if top != bool(found[3]):
            raise ValueError("the top and its price disagree")
        base, sides = int(found[4].split()[0]), int(found[5].split()[0])
        return _matching(
            q, lambda x: base * (2 if top else 1) * x * x + sides * 4 * x * (volume / (x * x))
        )
    if asked(REVENUE_OF):
        found = match(
            _scene(PRICE, _N, _N, "(.*?)", "(.*?)"),
            stem,
        )
        sold, price, rule = int(found[1]), int(found[2]), found[3]
        parsed = match(
            r"Each (\d+) dollar (raise|discount) means (\d+) (fewer|more) tickets? sold\.", rule
        )
        dollars, way, tickets = int(parsed[1]), parsed[2], int(parsed[3])
        up = way == "raise"
        if (parsed[4] == "fewer") != up:
            raise ValueError("a price rule that does not fit")
        sign = 1 if up else -1
        if dollars == 1:
            return _matching(q, lambda x: (price + sign * x) * (sold - sign * tickets * x))
        return _matching(q, lambda x: (price + sign * dollars * x) * (sold - sign * x))
    if asked(CHEAP_SIDE) or asked(CHEAP_COST):
        price = r"(1(?= dollar )|[2-9](?= dollars )) dollars?"
        volume, base, wall = (int(v) for v in match(_scene(CHEAP, _N, price, price), stem).groups())
        x, value = _best(
            lambda x: base * x * x + wall * 4 * x * (volume / (x * x)), "0.1", 60, False
        )
        return _rounded(value if asked(CHEAP_COST) else x)
    curve = mathread.read_expr(match(_scene(NEAR, _TEX), stem)[1])
    found = match(_scene(DISTANCE_OF, r"(-?\d+)", r"(-?\d+)"), last)
    a, b = int(found[1]), int(found[2])
    return _matching(q, lambda x: (x - a) ** 2 + (curve(x=x) - b) ** 2)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 90, "hard": 120},
        # scenes that differ only in scale are one question
        count={"easy": 15, "medium": 24, "hard": 20},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _s02(q, found) -> int:
    """The short fences: pens + 1 of them, and two long sides."""
    pens = {"two": 2, "three": 3, "four": 4}[found[1]]
    fence = int(found[2])
    x, _ = _best(lambda x: x * (fence - (pens + 1) * x) / 2, 0, fence / (pens + 1))
    return settled(x)


def _s04(q, found) -> int:
    volume = int(found[1])
    r, _ = _best(lambda r: mpmath.pi * r**2 + 2 * mpmath.pi * r * (volume / r**2), "0.1", 40, False)
    return settled(r)


def _s06(q, found) -> int:
    curve, height = mathread.read_expr(found[1]), mathread.read_expr(found[2])()
    x, _ = _best(lambda x: x**2 + (curve(x=x) - height) ** 2, "0.1", 10, False)
    return settled(x)


def _s07(q, found) -> Fraction:
    curve, a = mathread.read_expr(found[1]), int(found[2])
    x, _ = _best(lambda x: (x - a) ** 2 + curve(x=x) ** 2, 0, 20, False)
    return _rounded(x)


def _s08(q, found) -> int:
    product = int(found[1])
    _, value = _best(lambda x: x + product / x, "0.1", 200, False)
    return settled(value)


CHECKS = {
    "s08": asked(
        r"What is the least possible sum of two positive numbers whose product is §?",
        check=_s08,
    ),
    "s02": asked(
        r"A farmer makes a row of § equal rectangular pens with § feet of fence. Neighboring pens "
        r"share the fence between them.",
        r"What length, in feet, should each fence across the row, at the two ends and between "
        r"pens, have for the greatest total area?",
        check=_s02,
    ),
    "s04": asked(
        r"A can without a top holds \(§\pi\) cubic centimeters and is shaped like a circular "
        r"cylinder.",
        r"What radius, in centimeters, uses the least material?",
        check=_s04,
    ),
    "s06": asked(
        r"What is the positive \(x\)-coordinate of the point on the graph of \(y = §\) closest "
        r"to the point \(\left(0, §\right)\)?",
        check=_s06,
    ),
    "s07": asked(
        r"What is the \(x\)-coordinate of the point on the graph of \(y = §\) closest to the "
        r"point \((§, 0)\)?",
        check=_s07,
    ),
}
