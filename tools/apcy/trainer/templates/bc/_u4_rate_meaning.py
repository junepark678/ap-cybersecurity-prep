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


def _decimal(value: Fraction) -> str:
    """A terminating value as the exam writes it."""
    return str(value.numerator) if value.denominator == 1 else f"{float(value):g}"


def _s13(q) -> str:
    _, said = page(
        q,
        r"(The graph shows the mass \\\(W\(t\)\\\) of wheat in a grain store, in tonnes, after "
        r"\\\(t\\\) days\.)",
        FIG,
        r"At which time is wheat leaving the store fastest\?",
    )
    pieces = graphs(said)["W"]
    times = _options_at(q)
    fastest = min(times, key=lambda t: _slope(pieces, t))
    if _slope(pieces, fastest) >= 0:
        raise ValueError("no wheat leaves")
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
    said, at = page(
        q,
        r"The graph shows \\\(V'\(t\)\\\), the rate of change of the number of visitors "
        r"\\\(V\(t\)\\\) in a museum, in hundreds per hour\.",
        FIG,
        r"At what rate, in visitors per minute, is the number of visitors changing at "
        r"\\\(t = (\d+)\\\)\?",
    )
    per_hour = 100 * graph_value(graphs(said)["V'"], int(at))
    return _decimal(Fraction(per_hour) / 60)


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


def _s23(q) -> str:
    _, rows, at, grams = page(
        q,
        r"(The table gives the mass \\\(M\(t\)\\\), in grams, of a culture after \\\(t\\\) days, "
        r"and its rate \\\(M'\(t\)\\\), in grams per day\.)",
        r"(TABLE .*)",
        r"At the rate it has at \\\(t = (\d+)\\\), how many hours does the culture take to gain "
        r"(\d+) grams\?",
    )
    header, _, rates = table(rows)
    return _decimal(Fraction(int(grams), int(rates[header.index(at)])) * 24)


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
    _, rows, when = page(
        q,
        r"(The table gives \\\(n'\(t\)\\\), the rate of change of the number of herons in a marsh, "
        r"in birds per week, at four times\.)",
        r"(TABLE .*)",
        r"At the listed time when the number of herons is changing fastest, "
        r"how many more birds per week is it changing by than at \\\(t = (\d+)\\\)\?",
    )
    times, rates = table(rows)
    return str(max(abs(int(r)) for r in rates[1:]) - abs(int(rates[times.index(when)])))


def _s29(q) -> str:
    said, one, two = page(
        q,
        r"The graph shows the energy \\\(C\(q\)\\\), in megawatt-hours, that a data center uses "
        r"to handle \\\(q\\\) million requests\.",
        FIG,
        r"Which compares \\\(C'\((\d+)\)\\\) and \\\(C'\((\d+)\)\\\) correctly and says what the "
        r"comparison means\?",
    )
    points = sorted((int(x), int(y)) for x, y in re.findall(r"\((\d+), (\d+)\)", said))
    steps = [
        Fraction(y2 - y1, x2 - x1) for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False)
    ]
    if not int(one) < int(two) or not all(
        0 < a < b for a, b in zip(steps, steps[1:], strict=False)
    ):
        raise ValueError("the points do not rise ever more steeply")
    return option(q, rf"\\\(C'\({two}\) > C'\({one}\)\\\): near {two} million requests, .*")


def _s30(q) -> str:
    said, at = page(
        q,
        r"The graph shows \\\(R\(t\)\\\), the rate at which skiers arrive at the top of a "
        r"slope, in skiers per minute\. No skier leaves\.",
        FIG,
        r"Which is correct about \\\(t = (\d+)\\\)\?",
    )
    pieces = graphs(said)["R"]
    value, slope = graph_value(pieces, int(at)), _slope(pieces, int(at))
    if not (value > 0 > slope):
        raise ValueError("not a weakening entry")
    return option(
        q,
        rf"Skiers are arriving, and the arrival rate falls by {-slope} skiers per minute each "
        r"minute\.",
    )


def _s33(q) -> str:
    at, total, again, marginal = page(
        q,
        r"A 3D printer uses \\\(C\(x\)\\\) grams of filament to print \\\(x\\\) identical parts, "
        r"with \\\(C\((\d+)\) = (\d+)\\\) and \\\(C'\((\d+)\) = (\d+)\\\)\.",
        r"What happens to the average filament per part, \\\(\\frac\{C\(x\)\}\{x\}\\\), as "
        r"\\\(x\\\) increases past \d+\?",
    )
    if at != again or f"increases past {at}?" not in plain_text([q.stem[-1]]):
        raise ValueError("another count")
    step = Fraction(1, 1000)
    before = Fraction(int(total), int(at))
    after = (int(total) + int(marginal) * step) / (int(at) + step)
    if not after < before:
        raise ValueError("the average does not fall")
    return option(
        q, r"It falls, because one more part takes less filament than the average so far\."
    )


def _s34(q) -> str:
    inflow, outflow, at = page(
        q,
        r"People enter a stadium at \\\(R\(t\) = (.*)\\\) people per minute and leave at "
        r"\\\(S\(t\) = (.*)\\\) people per minute\.",
        r"Which describes the number of people inside at \\\(t = (\d+)\\\)\?",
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
    members, more, branches, opened = map(
        int,
        page(
            q,
            r"A cooperative has (\d+) members and gains (\d+) members per year\. It has (\d+) "
            r"branches and opens (\d+) branch(?:es)? per year\.",
            r"At what rate, in members per branch per year, is the number of members per branch "
            r"changing now\?",
        ),
    )
    step = Fraction(1, 10**9)
    change = (Fraction(members + more * step, 1) / (branches + opened * step)) - Fraction(
        members, branches
    )
    return _decimal(Fraction(round(change / step * 1000), 1000))


def _s38(q) -> str:
    _, rows, at = page(
        q,
        r"(A conveyor has moved \\\(A\(t\)\\\) kilograms of ore \\\(t\\\) minutes after it "
        r"started\.)",
        r"(TABLE .*)",
        r"Which is the best estimate, from the table, of what is happening at minute (\d+)\?",
    )
    header, values = table(rows)
    pairs = [(int(t), int(v)) for t, v in zip(header[1:], values[1:], strict=True)]
    low = max(pair for pair in pairs if pair[0] < int(at))
    high = min(pair for pair in pairs if pair[0] > int(at))
    rate = Fraction(high[1] - low[1], high[0] - low[0])
    return option(q, rf"The conveyor is moving ore at about {rate} kilograms per minute\.")


def _s39(q) -> str:
    _, rows = page(
        q,
        r"(The table gives, for two video channels, the number of subscribers \\\(P\\\) and its "
        r"rate of change \\\(P'\\\), in subscribers per month\.)",
        r"(TABLE .*)",
        r"Which comparison is right\?",
    )
    channels = {row[0]: (int(row[1]), int(row[2])) for row in table(rows)[1:]}
    more = max(channels, key=lambda n: channels[n][1])
    share = max(channels, key=lambda n: Fraction(channels[n][1], channels[n][0]))
    if more == share:
        return option(
            q, rf"Channel {more} adds more subscribers each month, and grows by a larger percent\."
        )
    return option(
        q,
        rf"Channel {more} adds more subscribers each month, "
        rf"and (?:channel )?{share} grows by a larger percent\.",
    )


def _s27(q) -> str:
    spent, said, at = page(
        q,
        r"A workshop's revenue is \\\(R\(n\)\\\) dollars after it has made \\\(n\\\) lamps, and "
        r"\\\(n\(t\)\\\) lamps have been made by hour \\\(t\\\)\. It also spends (\d+) "
        r"dollars every hour\. "
        r"It is known that (.*)\.",
        r"At what rate, in dollars per hour, is its profit rising at \\\(t = (\d+)\\\)\?",
    )
    known = {
        (name, int(x)): int(v)
        for name, x, v in re.findall(r"\\\((n|n'|R')\((\d+)\) = (\d+)\\\)", said)
    }
    at = int(at)
    return str(known["R'", known["n", at]] * known["n'", at] - int(spent))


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
    "s27": _s27,
}
