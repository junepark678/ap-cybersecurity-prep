"""Machine checks of the hand-written questions of sat-m-pda-02 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

from fractions import Fraction

from apcy.trainer.mathread import read_expr
from apcy.trainer.template import formulas
from apcy.trainer.templates.sat_math._measure import exact, says, walk
from apcy.trainer.templates.sat_math._written import choose, equals, same_as, text


def _s08(q):
    n = says(
        q,
        "Horizontal axis: Day. Vertical axis: Number of votes. Votes by day: Mon: #; Tue: "
        "#; Wed: #; Thu: #.",
        "Each member of a garden club voted once. What percent of the votes went to Tuesday?",
    )
    return n[1] * 100 / sum(n[:4])


def _s09(q):
    n = says(
        q,
        "Item | Amount (dollars) / Rent | # / Food | # / Travel | # / Savings | #",
        "The table shows how a monthly budget is divided. What percent of the budget goes "
        "to travel and savings together?",
    )
    return (n[2] + n[3]) * 100 / sum(n)


def _s10(q):
    n = says(
        q,
        "What is #% of #?",
    )
    return equals(q, n[0] / 100 * n[1])


def _s11(q):
    n = says(
        q,
        "The value of \\(y\\) is #% of the value of \\(x\\).",
        "Which equation shows this?",
    )
    share = n[0] / 100

    def right(c):
        return read_expr(formulas(c)[0].removeprefix("y = ")).exact(x=8) == 8 * share

    return choose(q, right)


def _s12(q):
    n = says(
        q,
        "A tent is on sale at #% off, and the sale saves a buyer $#.",
        "What was the price of the tent, in dollars, before the sale?",
    )
    return walk(lambda p: p * float(n[0]) / 100 - float(n[1]), 0, 10_000)


def _s13(q):
    n = says(
        q,
        "A bill for a meal is $#. The group adds a tip of #% of the bill and splits the "
        "total equally among # people.",
        "How many dollars does each person pay?",
    )
    return sum([n[0], n[0] * n[1] / 100]) / n[2]


def _s14(q):
    n = says(
        q,
        "Which of the following is equal to #% of #?",
    )

    def size(c):
        share, whole = text(c).split("% of ")
        return Fraction(share) * Fraction(whole)

    return choose(q, lambda c: size(c) == n[0] * n[1])


def _s15(q):
    n = says(
        q,
        "Horizontal axis: Month. Vertical axis: Sandwiches sold. Sold by month: Jan: #; "
        "Feb: #; Mar: #; Apr: #; May: #.",
        "In which month was the percent increase over the month before the greatest?",
    )
    sold = n
    months = ["February", "March", "April", "May"]
    grew = {m: (b - a) / a for m, a, b in zip(months, sold, sold[1:])}
    return choose(q, lambda c: grew[text(c)] == max(grew.values()))


def _s16(q):
    n = says(
        q,
        "Part of the yearly income | Tax rate on that part / Up to $# | #% / Above $# | #%",
        "By this table, what is the tax, in dollars, on a yearly income of $#?",
    )
    limit, low, _, high, income = n
    paid = sum(Fraction(low if dollar < limit else high, 100) for dollar in range(int(income)))
    return paid


def _s17(q):
    n = says(
        q,
        "A salesperson is paid $# a week plus #% of the sales above $# in that week. One "
        "week the salesperson was paid $#.",
        "What were the sales, in dollars, that week?",
    )
    base, rate, floor, paid = map(float, n)

    def over(sales):
        return base + max(sales - floor, 0) * rate / 100 - paid

    return walk(over, 0, 10**6)


def _s18(q):
    n = says(
        q,
        "A jacket has a price of \\(p\\) dollars. A coupon takes # dollars off, and then "
        "sales tax of #% is added to what is left.",
        "Which expression gives the number of dollars paid?",
    )
    off, tax = n
    return same_as(q, lambda p: (p - off) + (p - off) * tax / 100, "p")


def _s19(q):
    n = says(
        q,
        "The percent of a town's households that compost rose from #% to #%.",
        "By what percent did the percent of households that compost increase?",
    )
    return equals(q, (n[1] - n[0]) / n[0] * 100)


def _s20(q):
    n = says(
        q,
        "A beekeeping society grew by #% in a year, which was # more members.",
        "How many members does the society have now?",
    )
    return walk(lambda old: old * float(n[0]) / 100 - float(n[1]), 0, 10_000) + float(n[1])


def _s21(q):
    n = says(
        q,
        "The labelled points are A, B, C, D, E, F and G. Segment AE is labelled #. Segment "
        "EB has no label. Segment BC is labelled #. Segment CD has no label. Segment DG "
        "has no label. Segment GA has no label. Segment EF has no label. Segment FG has no "
        "label.",
        "In the figure, \\(AEFG\\) is a square inside the square \\(ABCD\\). What percent "
        "of the area of \\(ABCD\\) is outside \\(AEFG\\)?",
    )
    small, big = n[0], n[1]
    return (big * big - small * small) / (big * big) * 100


def _s22(q):
    n = says(
        q,
        "A shop buys a backpack for $# and sets its price #% above what it paid. Later the "
        "shop sells the backpack at #% off that price.",
        "How many dollars more than the shop paid does the buyer pay?",
    )
    paid, up, off = n
    tag = paid + paid * up / 100
    return tag - tag * off / 100 - paid


def _s23(q):
    n = says(
        q,
        "A #-liter drink is #% juice. Water is added until the drink is #% juice.",
        "How many liters of water are added?",
    )
    return walk(lambda w: float(n[0] * n[1]) / (float(n[0]) + w) - float(n[2]), 0, 10_000)


def _s24(q):
    n = says(
        q,
        "Class | Students | Percent who passed / A | # | #% / B | # | #%",
        "What percent of all the students in the two classes passed?",
    )
    a, share_a, b, share_b = n
    passed = sum(1 for k in range(int(a)) if k < a * share_a / 100)
    passed += sum(1 for k in range(int(b)) if k < b * share_b / 100)
    return Fraction(passed * 100, int(a + b))


def _s25(q):
    n = says(
        q,
        "Each side of a square is made #% longer.",
        "By what percent does the area of the square increase?",
    )
    side = 100
    longer = side + side * n[0] / 100
    return equals(q, (longer**2 - side**2) * 100 / side**2)


def _s26(q):
    n = says(
        q,
        "Store A sells a bicycle helmet at #% off its list price. Store B takes $# off the "
        "same list price and then takes #% off what is left.",
        "For what list price, in dollars, do the two stores charge the same amount?",
    )
    a, off, b = n

    def gap(p):
        return (p - p * float(a) / 100) - (p - float(off)) * (1 - float(b) / 100)

    return exact(walk(gap, 1, 10_000))


def _s27(q):
    n = says(
        q,
        "The price of a ticket to a fair rose by #%, and the money taken from ticket sales "
        "fell by #%.",
        "By what percent did the number of tickets sold fall?",
    )
    return 100 - walk(lambda k: (100 + float(n[0])) * k / 100 - (100 - float(n[1])), 0, 200)


def _s28(q):
    n = says(
        q,
        "Department | Sales this year (dollars) | Change from last year / Books | # | #% "
        "increase / Toys | # | #% decrease",
        "What were the total sales, in dollars, of the two departments last year?",
    )
    books, up, toys, down = n
    first = walk(lambda x: x * float(100 + up) / 100 - float(books), 0, 100_000)
    second = walk(lambda x: x * float(100 - down) / 100 - float(toys), 0, 100_000)
    return exact(first + second)


def _s29(q):
    n = says(
        q,
        "A load of # kilograms of cucumbers is #% water by mass. As the cucumbers dry, "
        "they lose only water, until they are #% water.",
        "What is the mass of the load then, in kilograms?",
    )
    return walk(lambda m: m * float(100 - n[2]) / 100 - float(n[0] * (100 - n[1])) / 100, 0, 1000)


def _s30(q):
    n = says(
        q,
        "The number \\(x\\) is #% greater than the number \\(y\\), and \\(y\\) is #% less "
        "than the number \\(z\\), where \\(z > #\\).",
        "The number \\(x\\) is what percent of \\(z\\)?",
    )
    more, less = n[0], n[1]
    z = Fraction(100)
    y = z - z * less / 100
    return equals(q, y + y * more / 100)


def _s31(q):
    n = says(
        q,
        "Year | Employees | Percent who work part time / # | # | #%",
        "By # the number of part-time employees was #% greater than in #, and the number "
        "of all employees was #% greater. What percent of the employees worked part time "
        "in #?",
    )
    _, staff, share, _, more, _, grown, _ = n
    part = staff * share / 100
    return (part + part * more / 100) / (staff + staff * grown / 100) * 100


CHECKS = {
    "s08": _s08,
    "s09": _s09,
    "s10": _s10,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
    "s16": _s16,
    "s17": _s17,
    "s18": _s18,
    "s19": _s19,
    "s20": _s20,
    "s21": _s21,
    "s22": _s22,
    "s23": _s23,
    "s24": _s24,
    "s25": _s25,
    "s26": _s26,
    "s27": _s27,
    "s28": _s28,
    "s29": _s29,
    "s30": _s30,
    "s31": _s31,
}
