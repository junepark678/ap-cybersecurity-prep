"""Machine checks of the computable questions of ``bc-u4-rate-meaning``.

Each reads the printed formula or sentence and takes the derivative numerically.
"""

from __future__ import annotations

import re
from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import plain_text
from apcy.trainer.templates.bc._depth622 import graphs, option, page, table
from apcy.trainer.templates.bc._shared import function_of_x, graph_value, match


def _fraction(value) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _s06(q) -> str:
    formula = match(
        r"A burning candle has mass \\\(m\(t\) = (.*)\\\) grams after \\\(t\\\) hours, for .*",
        plain_text([q.stem[0]]),
    )[1]
    at = int(
        match(
            r"At what rate, in grams per hour, is the mass decreasing at \\\(t = (\d+)\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    mass = mathread.read_expr(formula)
    with mpmath.workdps(mathread.DPS):
        return _fraction(-mpmath.diff(lambda t: mass(t=t), at))


def _s07(q) -> str:
    formula = match(
        r"A sunflower is \\\(h\(t\) = (.*)\\\) centimeters tall \\\(t\\\) weeks after .*",
        plain_text([q.stem[0]]),
    )[1]
    rate = int(
        match(
            r"How tall is it, in centimeters, when it is growing at (\d+) centimeters per week\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    height = mathread.read_expr(formula)
    with mpmath.workdps(mathread.DPS):
        when = mpmath.findroot(lambda t: mpmath.diff(lambda s: height(t=s), t) - rate, 1)
        return _fraction(height(t=when))


def _s08(q) -> str:
    factor = mpmath.mpf(
        match(r".*satisfies \\\(A'\(t\) = (-?[\d.]+) A\(t\)\\\)\.", plain_text([q.stem[0]]))[1]
    )
    mass = int(
        match(
            r"What is \\\(A''\(t\)\\\) at a time when \\\(A\(t\) = (\d+)\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    with mpmath.workdps(mathread.DPS):
        # the solution through that mass at time 0, differentiated twice
        return _fraction(mpmath.diff(lambda t: mass * mpmath.exp(factor * t), 0, 2))


def _s09(q) -> str:
    revenue, cost = map(
        int,
        match(
            r".*revenue is rising at (\d+) thousand dollars per month, and its cost is rising at "
            r"(\d+) thousand dollars per month\.",
            plain_text([q.stem[0]]),
        ).groups(),
    )
    match(
        r".*is its profit changing then\? Profit is revenue minus cost\.", plain_text([q.stem[-1]])
    )
    with mpmath.workdps(mathread.DPS):
        return _fraction(mpmath.diff(lambda t: revenue * t - cost * t, 0))


FIG = r"FIGURE (.*)"
NEAR = Fraction(1, 10**6)


def _slope(pieces: list, x) -> Fraction:
    """The slope of a drawn graph at a point inside one of its pieces."""
    found = {
        (graph_value(pieces, x + NEAR) - graph_value(pieces, x)) / NEAR,
        (graph_value(pieces, x) - graph_value(pieces, x - NEAR)) / NEAR,
    }
    (slope,) = found
    return slope


def _options_at(q) -> dict:
    """The options that name one time, as time -> id."""
    return {
        Fraction(match(r"\\\(t = ([\d.]+)\\\)", plain_text(content))[1]): name
        for name, content in q.options.items()
    }


def _s13(q) -> str:
    _, said = page(
        q,
        r"(The graph shows the amount of water \\\(W\(t\)\\\) in a "
        r"tank, in liters, after \\\(t\\\) "
        r"minutes\.)",
        FIG,
        r"At which time is water leaving the tank fastest\?",
    )
    pieces = graphs(said)["W"]
    times = _options_at(q)
    fastest = min(times, key=lambda t: _slope(pieces, t))
    if _slope(pieces, fastest) >= 0:
        raise ValueError("no water leaves")
    return times[fastest]


def _two_graphs(said: str) -> dict:
    return graphs(said.replace("The graphs of A, drawn solid, and B, drawn dashed. ", ""))


def _s14(q) -> str:
    said, at, faster, slower = page(
        q,
        r"The graphs show the depth, in meters, of two ponds, \\\(A\\\) and \\\(B\\\), after "
        r"\\\(t\\\) days\.",
        FIG,
        r"At \\\(t = (\d+)\\\), how many "
        r"meters per day faster is the depth of \\\(([AB])\\\) rising "
        r"than the depth of \\\(([AB])\\\)\?",
    )
    drawn_ = _two_graphs(said)
    return str(_slope(drawn_[faster], int(at)) - _slope(drawn_[slower], int(at)))


def _signs(value) -> str:
    return "<" if value < 0 else ">"


def _s15(q) -> str:
    said, at = page(
        q,
        r"The graph shows the temperature \\\(T\(t\)\\\) of a cellar, in degrees Celsius, after "
        r"\\\(t\\\) hours\.",
        FIG,
        r"Which describes \\\(t = (\d+)\\\)\?",
    )
    pieces = graphs(said)["T"]
    height, slope = graph_value(pieces, int(at)), _slope(pieces, int(at))
    return option(
        q,
        rf"\\\(T\({at}\) {_signs(height)} 0\\\) and \\\(T'\({at}\) {_signs(slope)} 0\\\)",
    )


def _s20(q) -> str:
    said, _ = page(
        q,
        r"The graph shows \\\(V'\(t\)\\\), the rate of change of the number of visitors "
        r"\\\(V\(t\)\\\) in a museum, in hundreds per hour\.",
        FIG,
        r"(At which time is the number of visitors increasing\?)",
    )
    pieces = graphs(said)["V'"]
    (only,) = (name for t, name in _options_at(q).items() if graph_value(pieces, t) > 0)
    return only


def _s21(q) -> str:
    said, _ = page(
        q,
        r"The graph shows \\\(S'\(t\)\\\), the rate of change of the amount "
        r"\\\(S\(t\)\\\) of compost in a heap, in kilograms per week\.",
        FIG,
        r"(On which interval is the amount of compost decreasing faster and faster\?)",
    )
    pieces = graphs(said)["S'"]
    good = []
    for name, content in q.options.items():
        low, high = map(int, match(r"\\\((\d+) < t < (\d+)\\\)", plain_text(content)).groups())
        middle = Fraction(low + high, 2)
        if graph_value(pieces, middle) < 0 and _slope(pieces, middle) < 0:
            good.append(name)
    (only,) = good
    return only


def _s22(q) -> str:
    said, _ = page(
        q,
        r"The graph shows the number of members \\\(N\(t\)\\\) of a club, in hundreds, \\\(t\\\) "
        r"years after it opened\.",
        FIG,
        r"(On which interval is the number rising, and more and more slowly\?)",
    )
    points = [
        (int(x), int(y)) for x, y in re.findall(r"\((\d+), (\d+)\)", said.split("It rises")[0])
    ]
    good = []
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        words = re.search(
            rf"(rises|falls) ever more (steeply|gently) (?:from )?(?:t = )?{x1} to {x2}", said
        )
        rises = y2 > y1 and words[1] == "rises" if words else y2 > y1
        if rises and words and words[2] == "gently":
            good.append(rf"\\\({x1} < t < {x2}\\\)")
    (only,) = good
    return option(q, only)


def _s23(q) -> str:
    _, rows, at = page(
        q,
        r"(The mass \\\(M\(t\)\\\) of a culture, in grams, is measured after \\\(t\\\) days, and "
        r"\\\(M''\\\) is negative throughout\. The table gives \\\(M\\\) and \\\(M'\\\) at three "
        r"times\.)",
        r"(TABLE .*)",
        r"Which is a sound conclusion about the culture at \\\(t = (\d+)\\\)\?",
    )
    header, _, rates = table(rows)
    if not int(rates[header.index(at)]) > 0:
        raise ValueError("not growing")
    return option(q, rf"It is growing, because \\\(M'\({at}\)\\\) is positive\.")


def _s25(q) -> str:
    base, growth, out, at = page(
        q,
        r"Water flows into a tank at \\\(R\(t\) = (\d+) \+ (\d+)t\\\) liters per minute and leaves "
        r"at a steady (\d+) liters per minute\.",
        r"At what rate, in liters per minute, is the amount of water changing at "
        r"\\\(t = (\d+)\\\)\?",
    )
    with mpmath.workdps(mathread.DPS):
        amount = lambda t: int(base) * t + int(growth) * t**2 / 2 - int(out) * t  # noqa: E731
        return _fraction(mpmath.diff(amount, int(at)))


def _s28(q) -> str:
    _, rows = page(
        q,
        r"(The table gives \\\(n'\(t\)\\\), the rate of change of the number of herons in a marsh, "
        r"in birds per week, at four times\.)",
        r"(TABLE .*)",
        r"At which of these times is the number of herons changing fastest\?",
    )
    header, rates = table(rows)
    speeds = {t: abs(int(v)) for t, v in zip(header[1:], rates[1:], strict=True)}
    return max(speeds, key=speeds.get)


def _s29(q) -> str:
    said, one, two = page(
        q,
        r"The graph shows the cost \\\(C\(q\)\\\), in thousands of dollars, of making \\\(q\\\) "
        r"hundred items\.",
        FIG,
        r"Which is true about \\\(C'\((\d+)\)\\\) and \\\(C'\((\d+)\)\\\)\?",
    )
    points = {int(x): int(y) for x, y in re.findall(r"\((\d+), (\d+)\)", said)}
    if "rises ever more steeply" not in said or not int(one) < int(two):
        raise ValueError("not a convex rising graph")
    if not points[int(two)] > points[int(one)]:
        raise ValueError("the cost does not rise")
    return option(q, rf"\\\(C'\({two}\) > C'\({one}\)\\\): near {two}00 items, each more item .*")


def _s30(q) -> str:
    said, at = page(
        q,
        r"The graph shows \\\(R\(t\)\\\), the rate at which water flows into a tank, in liters per "
        r"minute\. No water leaves\.",
        FIG,
        r"Which is correct about \\\(t = (\d+)\\\)\?",
    )
    pieces = graphs(said)["R"]
    value, slope = graph_value(pieces, int(at)), _slope(pieces, int(at))
    if not (value > 0 > slope):
        raise ValueError("not a weakening inflow")
    return option(
        q,
        rf"Water is flowing in, and the inflow rate falls by {-slope} liters per minute each "
        r"minute\.",
    )


def _s33(q) -> str:
    at, total, again, marginal = page(
        q,
        r"Making \\\(x\\\) chairs costs \\\(C\(x\)\\\) dollars, "
        r"with \\\(C\((\d+)\) = (\d+)\\\) and "
        r"\\\(C'\((\d+)\) = (\d+)\\\)\.",
        r"What happens to the average cost per chair, \\\(\\frac\{C\(x\)\}\{x\}\\\), as \\\(x\\\) "
        r"increases past \d+\?",
    )
    if at != again or f"increases past {at}?" not in plain_text([q.stem[-1]]):
        raise ValueError("another output")
    step = Fraction(1, 1000)
    before = Fraction(int(total), int(at))
    after = (int(total) + int(marginal) * step) / (int(at) + step)
    if not after < before:
        raise ValueError("the average does not fall")
    return option(q, r"It falls, because one more chair costs less than the average so far\.")


def _s34(q) -> str:
    inflow, outflow, at = page(
        q,
        r"Water flows into a tank at \\\(R\(t\) = (.*)\\\) liters per minute and drains at "
        r"\\\(S\(t\) = (.*)\\\) liters per minute\.",
        r"Which describes the amount of water at \\\(t = (\d+)\\\)\?",
    )
    into = function_of_x(inflow.replace("t", "x"))
    out = function_of_x(outflow.replace("t", "x"))
    with mpmath.workdps(mathread.DPS):
        net = lambda t: into(t) - out(t)  # noqa: E731
        value, slope = net(int(at)), mpmath.diff(net, int(at))
    way = "falling" if value < 0 else "rising"
    pace = f"{way} faster" if (value < 0) == (slope < 0) else "more slowly"
    joined = ", and " if (value < 0) == (slope < 0) else ", but "
    return option(q, rf"It is {way}{joined}{pace}\.")


def _s36(q) -> str:
    people, more, area, wider = map(
        int,
        page(
            q,
            r"A town has (\d+) people and grows by (\d+) people per year\. Its area is (\d+) "
            r"square kilometers and grows by (\d+) square kilometers? per year\.",
            r"Is the number of people per square kilometer rising or falling now\?",
        ),
    )
    step = Fraction(1, 1000)
    if not (people + more * step) / (area + wider * step) < Fraction(people, area):
        raise ValueError("the density does not fall")
    return option(q, r"Falling, because the area grows by a larger fraction .*")


def _s38(q) -> str:
    _, rows = page(
        q,
        r"(The table gives the height \\\(h\(t\)\\\) of a plant, its rate \\\(h'\(t\)\\\) and the "
        r"second derivative \\\(h''\(t\)\\\)\.)",
        r"(TABLE .*)",
        r"At which of these times is the plant getting taller, but more and more slowly\?",
    )
    header, _, first, second = table(rows)
    (only,) = (
        t for t, a, b in zip(header[1:], first[1:], second[1:], strict=True) if int(a) > 0 > int(b)
    )
    return only


def _s39(q) -> str:
    _, rows = page(
        q,
        r"(The table gives, for two towns, the population \\\(P\\\) and its rate of change "
        r"\\\(P'\\\), in people per year\.)",
        r"(TABLE .*)",
        r"Which comparison is right\?",
    )
    towns = {row[0]: (int(row[1]), int(row[2])) for row in table(rows)[1:]}
    more = max(towns, key=lambda n: towns[n][1])
    share = max(towns, key=lambda n: Fraction(towns[n][1], towns[n][0]))
    if more == share:
        return option(
            q, rf"Town {more} adds more people each year, and grows by a larger percent\."
        )
    return option(
        q,
        rf"Town {more} adds more people each year, "
        rf"and (?:town )?{share} grows by a larger percent\.",
    )


CHECKS = {
    "s06": _s06,
    "s07": _s07,
    "s08": _s08,
    "s09": _s09,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
    "s20": _s20,
    "s21": _s21,
    "s22": _s22,
    "s23": _s23,
    "s25": _s25,
    "s28": _s28,
    "s29": _s29,
    "s30": _s30,
    "s33": _s33,
    "s34": _s34,
    "s36": _s36,
    "s38": _s38,
    "s39": _s39,
}
