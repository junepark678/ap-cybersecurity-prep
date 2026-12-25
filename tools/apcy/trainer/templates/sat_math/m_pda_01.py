r"""Ratios, rates, proportional relationships and units.

``t1`` asks about rates and ratios: a unit rate used forward or backward and a two-part ratio
(easy); a three-part ratio and two machines at work together (medium); an average speed over two
legs and a ratio that changes when one group does (hard). ``t2`` asks about units: one printed
fact used either way (easy); a rate with two units to change, or a square or cubic unit (medium);
and a price or a density whose quantities are printed in another unit (hard).

``draw`` multiplies out from the unit rate or the share it chose. The solvers read the printed
sentences and go the other way: a proportion by cross products, a walk over every whole share for a
ratio, the pace of each leg for a speed, and for units the size of every unit in one smallest unit,
worked out from the printed facts alone.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import gcd
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Numeric,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)

SKILL = "sat-m-pda-01"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line


def _parts(count: int) -> str:
    return "1 part" if count == 1 else f"{count} parts"


def _drawn(families, rng: Random) -> Draft:
    """One family, drawn until it gives a question. Rejecting the whole draw instead would pick
    the family again and starve the ones that reject most."""
    family = rng.choice(families)
    for _ in range(500):
        try:
            return family(rng)
        except Reject:
            continue
    raise Reject(f"{family} gives nothing")


def _n(value) -> str:
    """A number as a test prints it in words: thousands separated, decimals not fractions."""
    value = Fraction(value)
    if value.denominator == 1:
        return f"{value.numerator:,}"
    text = f"{float(value):,.6f}".rstrip("0")
    if Fraction(text.replace(",", "")) != value:
        raise Reject("no exact decimal")
    return text


def _d(value) -> str:
    """The same inside a formula: no separators, a fraction where no decimal is exact."""
    value = Fraction(value)
    try:
        return _n(value).replace(",", "")
    except Reject:
        return mathwrite.number(value)


def _typed(key, slips, minimum: int = 2) -> Numeric:
    """A typed answer. A slip that gives an awkward fraction is one a student would not enter."""
    plain = [row for row in slips if Fraction(row[0]).denominator in (1, 2, 4, 5, 8, 10)]
    return Numeric(key, distract.near(key, plain, minimum=minimum), entry="sat")


def _whole(slips) -> list:
    """The slips that give a positive whole number, which a student could mistake for a count."""
    return [row for row in slips if Fraction(row[0]).denominator == 1 and row[0] > 0]


# -- t1, easy: a unit rate, or a two-part ratio -----------------------------------

# (who, what it does, what is counted)
RATES = (
    ("A pump", "moves", "liters of water"),
    ("A machine", "fills", "bottles"),
    ("A printer", "prints", "pages"),
    ("A bakery oven", "bakes", "rolls"),
)


def _rate(rng: Random) -> Draft:
    who, does, things = rng.choice(RATES)
    per = rng.randint(6, 30)
    first, later = rng.sample(range(3, 21), 2)
    total, wanted = per * first, per * later
    story = f"{who} {does} {total} {things} in {first} minutes at a constant rate."
    noun = things.split()[0]
    if rng.random() < 0.5:
        question = f"At this rate, what is the total after {later} minutes?"
        slips = _whole(
            [
                (
                    total + later - first,
                    f"The extra minutes were added to the count. Each minute adds {per}, not 1.",
                    "added-difference",
                ),
                (
                    Fraction(total * first, later),
                    "The ratio of the times was turned upside down: more time gives more, not "
                    "less.",
                    "wrong-way",
                ),
                (per, f"This is the number of {noun} in 1 minute only.", None),
                (
                    total * later,
                    f"The {total} {noun} take {first} minutes, so divide by {first} as well.",
                    "wrong-way",
                ),
                (
                    abs(wanted - total),
                    "This is only the difference between the two counts, not the count asked for.",
                    "added-difference",
                ),
            ]
        )
        key = wanted
        steps = [
            paragraph("Find what happens in one minute first:"),
            math(rf"{total} \div {first} = {per}", display=True),
            math(rf"{per} \cdot {later} = {wanted}", display=True),
        ]
        identity = f"forward {noun} {per} {first} {later}"
    else:
        question = f"At this rate, how many minutes does it take to reach a total of {wanted}?"
        slips = _whole(
            [
                (
                    first + abs(wanted - total),
                    f"The extra count was added to the minutes. A minute covers {per}, not 1.",
                    "added-difference",
                ),
                (
                    Fraction(wanted, total),
                    f"This counts the groups of {total}. Each group takes {first} minutes.",
                    None,
                ),
                (
                    Fraction(wanted, first),
                    f"The {wanted} was divided by the minutes, not by the number in one minute.",
                    "wrong-way",
                ),
                (
                    wanted * first,
                    f"Multiplying by {first} needs a division by {total} as well.",
                    "wrong-way",
                ),
                (
                    abs(later - first),
                    "This is how much the time differs, not the whole time.",
                    "added-difference",
                ),
            ]
        )
        key = later
        steps = [
            paragraph("Find what happens in one minute first:"),
            math(rf"{total} \div {first} = {per}", display=True),
            math(rf"{wanted} \div {per} = {later}", display=True),
        ]
        identity = f"backward {noun} {per} {first} {later}"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=_typed(key, slips),
        explanation=steps,
        identity=identity,
    )


# (where, first kind, second kind, all of them)
PAIRS = (
    ("box", "black pens", "blue pens", "pens"),
    ("shelter", "cats", "dogs", "animals"),
    ("garden", "rosebushes", "lilac bushes", "bushes"),
)


def _ratio(rng: Random) -> Draft:
    place, one, two, both = rng.choice(PAIRS)
    a, b = rng.sample(range(2, 10), 2)
    if gcd(a, b) != 1:
        raise Reject("a ratio in lowest terms")
    k = rng.randint(3, 12)
    first, second, total = a * k, b * k, (a + b) * k
    story = f"A {place} holds only {one} and {two}. The ratio of {one} to {two} is {a} to {b}."
    if rng.random() < 0.5:
        given = f"There are {total} {both} in the {place}."
        larger = rng.random() < 0.5
        share, rest = sorted((a, b), reverse=larger)
        key, other = share * k, rest * k
        question = f"How many are in the {'larger' if larger else 'smaller'} of the two groups?"
        slips = _whole(
            [
                (other, "This is the number in the other group.", None),
                (
                    Fraction(total * share, rest),
                    f"The {share} was compared with the other part, not with all {a + b} parts.",
                    "part-not-whole",
                ),
                (
                    Fraction(total, share),
                    f"The total was split into {share} parts. It holds {a + b} parts.",
                    "part-not-whole",
                ),
                (k, "This is the size of one part of the ratio.", None),
                (
                    total * share,
                    f"The total was multiplied by {share} without being divided by {a + b}.",
                    "wrong-way",
                ),
            ]
        )
        steps = [
            paragraph(f"The ratio has {a} + {b} = {a + b} equal parts, so one part is:"),
            math(rf"{total} \div {a + b} = {k}", display=True),
            paragraph(f"The group with {share} parts has:"),
            math(rf"{share} \cdot {k} = {key}", display=True),
        ]
    else:
        given = f"There are {first} {one} in the {place}."
        ask_total = rng.random() < 0.5
        upside = Fraction(first * a, b)
        slips = [
            (
                first + b - a,
                "The ratio compares by multiplying. Adding the difference does not keep it.",
                "added-difference",
            ),
            (upside, f"The ratio was turned round: {one} take {a} parts, not {b}.", "wrong-way"),
            (k, "This is the size of one part of the ratio.", None),
        ]
        if ask_total:
            key = total
            question = "How many are there in the two groups together?"
            slips += [
                (second, f"This is the number of {two} alone.", None),
                (first + b, f"{b} is a number of parts, not a number of {two}.", "part-not-whole"),
            ]
            steps = [
                paragraph(f"{first} {one} are {a} parts, so one part is {k}. All {a + b} parts:"),
                math(rf"{a + b} \cdot {k} = {total}", display=True),
            ]
        else:
            key = second
            question = "How many are there of the other kind?"
            slips += [
                (total, f"This counts all the {both}, both kinds.", "part-not-whole"),
                (
                    first * b,
                    f"{first} was multiplied by {b} without being divided by {a}.",
                    "wrong-way",
                ),
            ]
            steps = [
                paragraph(f"{first} {one} are {a} parts, so one part is {k}. Then:"),
                math(rf"{b} \cdot {k} = {second}", display=True),
            ]
        slips = _whole(slips)
    return Draft(
        stem=[paragraph(f"{story} {given}"), paragraph(question)],
        answer=_typed(key, slips),
        explanation=steps,
        identity=f"ratio {place} {a} {b} {k} {question}",
    )


# -- t1, medium: three parts, or two machines at once -----------------------------

# (what, the three things); all are weighed in kilograms
MIXES = (
    ("A trail mix", ("nuts", "raisins", "seeds")),
    ("A concrete mix", ("gravel", "sand", "cement")),
    ("A potting mix", ("compost", "bark", "grit")),
)


def _three(rng: Random) -> Draft:
    what, names = rng.choice(MIXES)
    unit = "kilograms"
    shares = rng.sample(range(1, 8), 3)
    if gcd(*shares) != 1:
        raise Reject("a ratio in lowest terms")
    k = rng.choice((4, 5, 6, 8, 12, 15, 20, 25, 30, 40))
    total = sum(shares) * k
    a, b, c = shares
    story = (
        f"{what} is made of {names[0]}, {names[1]}, and {names[2]} in the ratio {a} to {b} to {c}."
    )
    ask = rng.choice(("difference", "one", "whole"))
    i, j = shares.index(max(shares)), shares.index(min(shares))
    if ask == "difference":
        given = f"A batch of this mix has {total} {unit}."
        question = (
            f"How many more {unit} of the largest ingredient than of the smallest are in the batch?"
        )
        key = (shares[i] - shares[j]) * k
        slips = [
            (shares[i] * k, f"This is all the {names[i]}. Take away the {names[j]}.", None),
            (shares[i] - shares[j], f"This counts parts. One part is {k} {unit}.", None),
            (
                Fraction(total * (shares[i] - shares[j]), shares[i]),
                f"The total was divided by {shares[i]}. It holds {sum(shares)} parts.",
                "part-not-whole",
            ),
        ]
        steps = [
            paragraph(f"There are {a} + {b} + {c} = {sum(shares)} equal parts, so one part is:"),
            math(rf"{total} \div {sum(shares)} = {k}", display=True),
            paragraph(f"The two differ by {shares[i]} - {shares[j]} parts:"),
            math(rf"{shares[i] - shares[j]} \cdot {k} = {key}", display=True),
        ]
    elif ask == "one":
        if rng.random() < 0.5:
            i = j
        which = "largest" if shares[i] == max(shares) else "smallest"
        given = f"A batch of this mix has {total} {unit}."
        question = f"How many {unit} of the {which} ingredient are in the batch?"
        key = shares[i] * k
        slips = [
            (
                Fraction(total * shares[i], sum(shares) - shares[i]),
                f"This compares the {names[i]} with the other two ingredients, not with all three.",
                "part-not-whole",
            ),
            (Fraction(total, 3), "The three things do not come in equal amounts.", None),
            (k, f"This is one part. The mix has {shares[i]} parts of {names[i]}.", None),
        ]
        steps = [
            paragraph(f"There are {a} + {b} + {c} = {sum(shares)} equal parts, so one part is:"),
            math(rf"{total} \div {sum(shares)} = {k}", display=True),
            math(rf"{shares[i]} \cdot {k} = {key}", display=True),
        ]
    else:
        given = f"A batch of this mix has {shares[j] * k} {unit} of {names[j]}."
        question = f"How many {unit} does the whole batch have?"
        key = total
        slips = [
            (
                shares[j] * k * sum(shares),
                f"The {shares[j] * k} {unit} are {shares[j]} parts, not one. Divide first.",
                "wrong-way",
            ),
            (shares[j] * k * 3, "The three things do not come in equal amounts.", None),
            (
                Fraction(shares[j] * k * shares[j], sum(shares)),
                "The fraction was turned upside down: the batch is more than one of its parts.",
                "wrong-way",
            ),
        ]
        steps = [
            paragraph(f"The mix has {_parts(shares[j])} of {names[j]}, so one part is:"),
            math(rf"{shares[j] * k} \div {shares[j]} = {k}", display=True),
            paragraph(f"The whole has {a} + {b} + {c} = {sum(shares)} parts:"),
            math(rf"{sum(shares)} \cdot {k} = {total}", display=True),
        ]
    return Draft(
        stem=[paragraph(f"{story} {given}"), paragraph(question)],
        answer=_typed(key, slips),
        explanation=steps,
    )


# (two workers, what they do, what is counted)
TEAMS = (
    ("Printer R", "printer S", "prints", "pages"),
    ("Pump R", "pump S", "moves", "gallons of water"),
)


def _together(rng: Random) -> Draft:
    one, two, does, things = rng.choice(TEAMS)
    r, s = rng.sample((6, 8, 10, 12, 15, 18, 20, 24, 25, 30, 36, 40), 2)
    a, b = rng.sample((2, 3, 4, 5, 6, 8), 2)
    minutes = rng.randint(4, 15)
    job = (r + s) * minutes
    noun = things.split()[0]
    alone = Fraction(job, r) + Fraction(job, s)
    slips = [
        (
            alone,
            "The two times alone were added. Working at once takes less time than either one.",
            "added-difference",
        ),
        (
            Fraction(2 * job, r + s),
            "The two rates were averaged. Working at once, their rates add.",
            None,
        ),
        (Fraction(job, r), f"This is the time for {one} alone.", "part-not-whole"),
        (Fraction(job, s), f"This is the time for {two} alone.", "part-not-whole"),
    ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                f"{one} {does} {r * a} {things} in {a} minutes, and {two} {does} {s * b} {noun} "
                f"in {b} minutes. Each works at a constant rate. The two are given a job of "
                f"{job} {noun}."
            ),
            paragraph("Working at the same time, how many minutes do they need for the job?"),
        ],
        answer=_typed(minutes, slips),
        explanation=[
            paragraph(f"Each minute, {one} {does} {r} and {two} {does} {s}. Rates add:"),
            math(rf"{r} + {s} = {r + s}", display=True),
            math(rf"{job} \div {r + s} = {minutes}", display=True),
        ],
    )


# -- t1, hard: an average speed, or a ratio that changes --------------------------

# (who, the verb in the past, unit of distance, unit of speed, speeds)
TRIPS = (
    ("A cyclist", "rode", "miles", "miles per hour", (8, 10, 12, 15, 16, 18, 20)),
    ("A driver", "drove", "miles", "miles per hour", (20, 25, 30, 40, 45, 50, 60)),
    ("A hiker", "walked", "kilometers", "kilometers per hour", (2, 3, 4, 5, 6)),
    ("A boat", "traveled", "kilometers", "kilometers per hour", (12, 15, 20, 24, 30)),
)


def _speed(rng: Random) -> Draft:
    who, went, unit, per, speeds = rng.choice(TRIPS)
    v, w = rng.sample(speeds, 2)
    s, t = rng.sample((1, 2, 3, 4, 5, 6), 2)
    d, e = v * s, w * t
    average = Fraction(d + e, s + t)
    plain = Fraction(v + w, 2)
    if average.denominator not in (1, 2, 4, 5) or abs(average - plain) < 1 or d == e:
        raise Reject("a clean average that is not the plain one")
    by_distance = rng.random() < 0.5
    if by_distance:
        story = f"{who} {went} {d} {unit} at {v} {per} and then {e} {unit} at {w} {per}."
    else:
        story = (
            f"{who} {went} for {s} hours at {v} {per} and then for {t} hours at {w} {per}."
            if 1 not in (s, t)
            else f"{who} {went} at {v} {per} for {s} hour{'s' if s > 1 else ''} and then at "
            f"{w} {per} for {t} hour{'s' if t > 1 else ''}."
        )
    slips = [
        (
            plain,
            "The two speeds were averaged. The speed kept up for longer counts for more.",
            None,
        ),
        (Fraction(d + e, 2), "The distance was divided by 2 legs, not by the hours.", None),
        (
            Fraction(d * v + e * w, d + e),
            "Each speed was counted by its distance. It counts by the time it lasted.",
            None,
        ),
        (
            Fraction(s + t, d + e),
            "Time was divided by distance. Speed is distance over time.",
            "wrong-way",
        ),
    ]
    first = (
        rf"The legs took \({d} \div {v} = {s}\) and \({e} \div {w} = {t}\) hours."
        if by_distance
        else rf"The legs were \({v} \cdot {s} = {d}\) and \({w} \cdot {t} = {e}\) {unit} long."
    )
    return Draft(
        stem=[
            paragraph(story),
            paragraph("What was the average speed for the whole trip, in the same units?"),
        ],
        answer=_typed(average, slips),
        explanation=[
            paragraph(f"{first} Divide all the distance by all the time:"),
            math(rf"\frac{{{d} + {e}}}{{{s} + {t}}} = {_d(average)}", display=True),
        ],
        identity=f"speed {who} {v} {w} {s} {t} {by_distance}",
    )


# (where, the group that changes, the group that stays)
GROUPS = (
    ("An animal shelter", "cats", "dogs"),
    ("A library cart", "novels", "atlases"),
    ("A plant stand", "ferns", "cactuses"),
)


def _changed(rng: Random) -> Draft:
    where, moving, staying = rng.choice(GROUPS)
    a, b = rng.sample(range(2, 10), 2)
    k = rng.randint(3, 15)
    step = rng.choice((1, -1)) * rng.randint(2, 30)
    now = a * k + step
    if gcd(a, b) != 1 or now <= 2:
        raise Reject("a ratio in lowest terms and some left")
    common = gcd(now, b * k)
    p, q = now // common, b * k // common
    if q == b or p > 15 or q > 15 or p == q or abs(step) == a:
        raise Reject("the two ratios count in parts of different size")
    arrived = step > 0
    change = (
        f"After {step} more {moving} are brought in"
        if arrived
        else f"After {-step} {moving} are taken away"
    )
    ask = rng.choice(("stay", "first", "now"))
    keys = {"stay": b * k, "first": a * k, "now": now}
    question = {
        "stay": "How many are there of the kind that did not change?",
        "first": "Of the kind that changed, how many were there before the change?",
        "now": "Of the kind that changed, how many are there after the change?",
    }[ask]
    key = keys[ask]
    named = {
        "stay": f"This is the number of {staying}, the kind that did not change.",
        "first": f"This is the number of {moving} before the change.",
        "now": f"This is the number of {moving} after the change.",
    }
    others = [(value, named[name]) for name, value in keys.items() if name != ask]
    scale = Fraction(abs(step), abs(p - a)) if p != a else None
    slips = []
    if scale and (p - a) * step > 0:
        wrong = {"stay": b * scale, "first": a * scale, "now": p * scale}[ask]
        slips.append(
            (
                wrong,
                f"The {abs(step)} was set against {a} and {p} as if both ratios had parts of one "
                f"size. The number of {staying} fixes each size.",
                "added-difference",
            )
        )
    slips += [
        *((value, note, None) for value, note in others),
        (
            {"stay": b, "first": a, "now": p}[ask] * abs(step),
            f"The {abs(step)} was taken as one part of the ratio. It is a count.",
            "part-not-whole",
        ),
    ]
    # The count that stays, b * k, is a multiple of q and of b.
    return Draft(
        stem=[
            paragraph(
                f"{where} has {moving} and {staying} in the ratio {a} to {b}. {change}, and no "
                f"{staying} come or go, the ratio of {moving} to {staying} is {p} to {q}."
            ),
            paragraph(question),
        ],
        answer=_typed(key, _whole(slips)),
        explanation=[
            paragraph(rf"With {a}n {moving} and {b}n {staying} at first, the new ratio says:"),
            math(
                rf"\frac{{{a}n {'+' if arrived else '-'} {abs(step)}}}{{{b}n}} = "
                rf"\frac{{{p}}}{{{q}}}",
                display=True,
            ),
            paragraph(
                rf"Cross-multiplying gives \(n = {k}\): {a * k} {moving} at first, {now} after, "
                f"and {b * k} {staying}."
            ),
        ],
    )


T1 = {"easy": (_rate, _ratio), "medium": (_three, _together), "hard": (_speed, _changed)}


def draw_rates(rng: Random, level: str) -> Draft:
    return _drawn(T1[level], rng)


# -- t2: units ----------------------------------------------------------------------

# (the sentence, the larger unit, its plural, the smaller unit, how many)
SINGLE = (
    ("A roll of ribbon is {} long.", "yard", "yards", "feet", 3),
    ("A shelf is {} long.", "foot", "feet", "inches", 12),
    ("A parcel has a mass of {}.", "kilogram", "kilograms", "grams", 1000),
    ("A sack of flour weighs {}.", "pound", "pounds", "ounces", 16),
    ("A jug holds {} of cider.", "gallon", "gallons", "cups", 16),
)


def _one_fact(rng: Random) -> Draft:
    text, big, bigs, small, f = rng.choice(SINGLE)
    down = rng.random() < 0.5  # from the larger unit to the smaller
    count = Fraction(rng.randint(3, 40))
    if f in (12, 16, 1000) and rng.random() < 0.5:
        count += Fraction(1, 2) if f != 1000 else Fraction(rng.choice((1, 3, 7)), 10)
    fine = count * f
    if fine.denominator != 1:
        raise Reject("whole small units")
    given, key, goal = (count, fine, small) if down else (fine, count, bigs)
    unit = bigs if down else small
    other = Fraction(given, f) if down else given * f
    how, doing = ("Multiply", "multiplying") if down else ("Divide", "dividing")
    slips = [
        (
            other,
            f"{'Divided' if down else 'Multiplied'} the wrong way: a {big} is the larger unit, so "
            f"the number of {goal} is {'larger' if down else 'smaller'} than the number of {unit}.",
            "wrong-way",
        ),
        (given + f, f"Units convert by {doing} by {f:,}, not by adding {f:,}.", None),
    ]
    op = r"\cdot" if down else r"\div"
    return Draft(
        stem=[
            paragraph(f"{text.format(f'{_n(given)} {unit}')} (1 {big} = {f:,} {small})"),
            paragraph("What is this measurement in the other unit?"),
        ],
        answer=_typed(key, slips, minimum=1),
        explanation=[
            paragraph(
                f"Each {big} holds {f:,} {small}, so the number of {goal} is "
                f"{'larger' if down else 'smaller'}. {how} by {f:,}:"
            ),
            math(rf"{_d(given)} {op} {f} = {_d(key)}", display=True),
        ],
    )


def _speed_units(rng: Random) -> Draft:
    to_seconds = rng.random() < 0.5
    ms = rng.choice((5, 10, 15, 20, 25, 30, 35, 40, 45)) if to_seconds else rng.randint(4, 45)
    kmh = Fraction(ms * 18, 5)
    thing = rng.choice(("A train", "A cyclist", "A boat", "A drone", "A car"))
    given, key = (kmh, ms) if to_seconds else (ms, kmh)
    unit, goal = (
        ("kilometers per hour", "meters per second")
        if to_seconds
        else ("meters per second", "kilometers per hour")
    )
    facts = "(1 kilometer = 1,000 meters; 1 hour = 3,600 seconds)"
    if to_seconds:
        slips = [
            (
                given * 1000,
                "Kilometers became meters, but the hour was not turned into seconds.",
                "one-unit",
            ),
            (
                given * Fraction(18, 5),
                "Both conversions were done the wrong way round.",
                "wrong-way",
            ),
            (
                Fraction(given, 3600),
                "The hour became seconds, but kilometers were not turned into meters.",
                "one-unit",
            ),
        ]
        steps = [
            paragraph(f"In one hour it goes {_n(given * 1000)} meters. An hour is 3,600 seconds:"),
            math(rf"{_d(given * 1000)} \div 3600 = {key}", display=True),
        ]
    else:
        slips = [
            (
                given * 3600,
                "Seconds became an hour, but meters were not turned into kilometers.",
                "one-unit",
            ),
            (
                given * Fraction(5, 18),
                "Both conversions were done the wrong way round.",
                "wrong-way",
            ),
            (
                Fraction(given, 1000),
                "Meters became kilometers, but the second was not turned into an hour.",
                "one-unit",
            ),
        ]
        steps = [
            paragraph(f"In one hour, which is 3,600 seconds, it goes {_n(given * 3600)} meters:"),
            math(rf"{given * 3600} \div 1000 = {_d(key)}", display=True),
        ]
    return Draft(
        stem=[
            paragraph(f"{thing} moves at {_n(given)} {unit}. {facts}"),
            paragraph(f"What is this speed in {goal}?"),
        ],
        answer=_typed(key, slips),
        explanation=steps,
    )


def _flow_units(rng: Random) -> Draft:
    what = rng.choice(("A leaking tap loses", "A drip line gives out", "A small pump moves"))
    up = rng.random() < 0.5  # from cups per hour to gallons per day
    cups = 2 * rng.randint(1, 30)
    gallons = Fraction(cups * 24, 16)
    given, key = (cups, gallons) if up else (gallons, cups)
    facts = "(1 gallon = 16 cups; 1 day = 24 hours)"
    if up:
        unit, question = "cups of water per hour", "How many gallons per day is this?"
        slips = [
            (
                given * 24,
                "This is cups per day. The cups were not turned into gallons.",
                "one-unit",
            ),
            (
                Fraction(given, 16),
                "This is gallons per hour. A day has 24 of those hours.",
                "one-unit",
            ),
            (
                Fraction(given * 16, 24),
                "Both conversions were done the wrong way round.",
                "wrong-way",
            ),
        ]
        steps = [
            paragraph(f"In a day it is 24 times as much: {given * 24} cups. Then, in gallons:"),
            math(rf"{given * 24} \div 16 = {_d(key)}", display=True),
        ]
    else:
        unit, question = "gallons of water per day", "How many cups per hour is this?"
        slips = [
            (given * 16, "This is cups per day. A day has 24 hours to share them.", "one-unit"),
            (Fraction(given, 24), "This is gallons per hour. Each gallon is 16 cups.", "one-unit"),
            (
                Fraction(given * 24, 16),
                "Both conversions were done the wrong way round.",
                "wrong-way",
            ),
        ]
        steps = [
            paragraph(f"In a day it is {_n(given * 16)} cups. Share them over 24 hours:"),
            math(rf"{_d(given * 16)} \div 24 = {key}", display=True),
        ]
    return Draft(
        stem=[paragraph(f"{what} {_n(given)} {unit}. {facts}"), paragraph(question)],
        answer=_typed(key, slips),
        explanation=steps,
    )


# (the thing, its larger unit, the smaller, the plural of the smaller, how many, dimensions)
SHAPES = (
    ("A patio has an area of", "yard", "yards", "foot", "feet", 3, 2),
    ("A tabletop has an area of", "foot", "feet", "inch", "inches", 12, 2),
    ("A sheet of metal has an area of", "meter", "meters", "centimeter", "centimeters", 100, 2),
    ("A load of soil has a volume of", "yard", "yards", "foot", "feet", 3, 3),
)


def _powers(rng: Random) -> Draft:
    text, big, bigs, small, smalls, f, power = rng.choice(SHAPES)
    word = {2: "square", 3: "cubic"}[power]
    measure = {2: "area", 3: "volume"}[power]
    down = rng.random() < 0.5
    count = Fraction(rng.randint(2, 30 if f < 100 else 9))
    if f == 100:
        count = Fraction(rng.randint(2, 9), rng.choice((1, 2, 4)))
    fine = count * f**power
    if fine.denominator != 1:
        raise Reject("whole small units")
    given, key = (count, fine) if down else (fine, count)
    unit = f"{word} {bigs if down else smalls}"
    step = (lambda x, by: x * by) if down else (lambda x, by: Fraction(x, by))
    slips = [
        (
            step(given, f),
            f"This uses 1 {big} = {f} {smalls} only once. A {word} unit needs it "
            f"{'twice' if power == 2 else 'three times'}.",
            "one-unit",
        ),
        (
            step(given, power * f),
            f"The {f} was {'doubled' if power == 2 else 'tripled'}. It has to appear "
            f"{'twice' if power == 2 else 'three times'} as a factor, "
            f"not be multiplied by {power}.",
            "one-unit",
        ),
        (
            Fraction(given, f**power) if down else given * f**power,
            "The factor is right and was used the wrong way round.",
            "wrong-way",
        ),
    ]
    op = r"\cdot" if down else r"\div"
    product = " \\cdot ".join([str(f)] * power)
    return Draft(
        stem=[
            paragraph(f"{text} {_n(given)} {unit}. (1 {big} = {f} {smalls})"),
            paragraph(f"What is this {measure} in the other unit?"),
        ],
        answer=_typed(key, slips),
        explanation=[
            paragraph(f"A {word} {big} is {f} {smalls} along every edge, so it holds"),
            math(f"{product} = {f**power}", display=True),
            paragraph(f"{word} {smalls}."),
            math(rf"{_d(given)} {op} {f**power} = {_d(key)}", display=True),
        ],
    )


def _floor(rng: Random) -> Draft:
    """A price per square unit and a floor or wall measured in the other unit."""
    carpet = rng.random() < 0.5  # priced by the square yard, measured in feet
    if carpet:
        price = rng.randint(12, 48)
        length, width = rng.randint(7, 24), rng.randint(7, 24)
        yards = Fraction(length * width, 9)
        if yards.denominator != 1 or length == width:
            raise Reject("whole square yards")
        key = price * yards
        story = (
            f"Carpet costs ${price} per square yard. A floor is a rectangle {length} feet long "
            f"and {width} feet wide. (1 yard = 3 feet)"
        )
        question = "What is the cost, in dollars, of the carpet that covers the floor exactly?"
        slips = [
            (
                price * length * width,
                "The price is for a square yard, not for a square foot.",
                "one-unit",
            ),
            (
                Fraction(price * length * width, 3),
                "The area was divided by 3. A square yard holds 9 square feet.",
                "one-unit",
            ),
            (
                price * length * width * 9,
                "Square feet become square yards by dividing by 9.",
                "wrong-way",
            ),
        ]
        steps = [
            paragraph(
                rf"The floor is \({length} \cdot {width} = {length * width}\) square feet. A "
                "square yard is 9 of them:"
            ),
            math(rf"{length * width} \div 9 = {yards}", display=True),
            math(rf"{yards} \cdot {price} = {key}", display=True),
        ]
        identity = f"carpet {price} {length} {width}"
    else:
        price = rng.randint(3, 15)
        length, width = rng.randint(2, 9), rng.randint(2, 6)
        if length <= width:
            raise Reject("a wall longer than it is high")
        key = price * length * width * 9
        story = (
            f"Tile costs ${price} per square foot. A wall is a rectangle {length} yards long and "
            f"{width} yards high. (1 yard = 3 feet)"
        )
        question = "What is the cost, in dollars, of the tile that covers the wall exactly?"
        slips = [
            (
                price * length * width,
                "The area is in square yards and the price is per square foot.",
                "one-unit",
            ),
            (price * length * width * 3, "A square yard is 9 square feet, not 3.", "one-unit"),
            (
                Fraction(price * length * width, 9),
                "Square yards become square feet by multiplying by 9.",
                "wrong-way",
            ),
        ]
        steps = [
            paragraph(rf"In feet the wall is \({3 * length}\) by \({3 * width}\):"),
            math(rf"{3 * length} \cdot {3 * width} = {9 * length * width}", display=True),
            math(rf"{9 * length * width} \cdot {price} = {key}", display=True),
        ]
        identity = f"tile {price} {length} {width}"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=_typed(key, slips),
        explanation=steps,
        identity=identity,
    )


def _density(rng: Random) -> Draft:
    what = rng.choice(("A metal", "An alloy"))
    density = rng.choice((3, 4, 5, 6, 7, 8, 9))
    thousandths = rng.choice((2, 3, 4, 5, 6, 8, 12, 15, 25, 40))
    volume = Fraction(thousandths, 1000)
    key = density * thousandths
    return Draft(
        stem=[
            paragraph(
                f"{what} has a density of {density} grams per cubic centimeter. A block of it has "
                f"a volume of {_n(volume)} cubic meter. (1 meter = 100 centimeters; "
                "1 kilogram = 1,000 grams)"
            ),
            paragraph("What is the mass of the block, in kilograms?"),
        ],
        answer=_typed(
            key,
            [
                (
                    Fraction(density * thousandths, 10000),
                    "The volume was changed by 100 once. A cubic meter is 100 times 100 times "
                    "100 cubic centimeters.",
                    "one-unit",
                ),
                (
                    density * thousandths * 1000,
                    "This is the mass in grams. 1,000 make a kilogram.",
                    "one-unit",
                ),
                (
                    Fraction(density * thousandths, 100),
                    "The volume was changed by 100 twice. A cubic unit needs it 3 times.",
                    "one-unit",
                ),
            ],
        ),
        explanation=[
            paragraph(
                r"A cubic meter holds \(100 \cdot 100 \cdot 100 = 1000000\) cubic centimeters."
            ),
            math(rf"{_d(volume)} \cdot 1000000 = {thousandths * 1000}", display=True),
            paragraph(f"Each one has a mass of {density} grams, and 1,000 grams make a kilogram:"),
            math(rf"{thousandths * 1000} \cdot {density} \div 1000 = {key}", display=True),
        ],
    )


T2 = {
    "easy": (_one_fact,),
    "medium": (_speed_units, _flow_units, _powers),
    "hard": (_floor, _density),
}


def draw_units(rng: Random, level: str) -> Draft:
    return _drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------

_NUMBER = r"[\d,]+(?:\.\d+)?"


def _f(text: str) -> Fraction:
    return Fraction(text.replace(",", ""))


def _match(pattern: str, text: str) -> re.Match:
    found = re.fullmatch(pattern.replace("N", f"({_NUMBER})"), text)
    if not found:
        raise ValueError(f"unknown sentence: {text!r}")
    return found


def _solve_rate(story: str, question: str) -> Fraction:
    _, total, _, first = _match(
        r"A [a-z ]+? (moves|fills|prints|bakes) N ([a-z ]+?) in N minutes at a constant rate\.",
        story,
    ).groups()
    total, first = _f(total), _f(first)
    forward = re.fullmatch(
        rf"At this rate, what is the total after ({_NUMBER}) minutes\?", question
    )
    if forward:
        return total * _f(forward[1]) / first  # total : first = x : later
    wanted = _match(
        r"At this rate, how many minutes does it take to reach a total of N\?", question
    )
    return first * _f(wanted[1]) / total


def _solve_ratio(story: str, question: str) -> Fraction:
    found = _match(
        r"A [a-z]+ holds only (.+?) and (.+?)\. The ratio of \1 to \2 is N to N\. "
        r"There are N (.+?) in the [a-z]+\.",
        story,
    )
    one, two, a, b, given, what = found.groups()
    a, b, given = int(a), int(b), int(given)
    # Every whole number of the first kind and of the second, kept in the ratio and matching
    # what is stated.
    ((first, second),) = [
        (a * k, b * k)
        for k in range(1, given + 1)
        if {one: a * k, two: b * k}.get(what, (a + b) * k) == given
    ]
    answers = {
        "How many are in the larger of the two groups?": max(first, second),
        "How many are in the smaller of the two groups?": min(first, second),
        "How many are there in the two groups together?": first + second,
        "How many are there of the other kind?": second,
    }
    return Fraction(answers[question])


def _solve_mix(story: str, question: str) -> Fraction:
    found = _match(
        r"A [a-z]+ mix is made of (.+?), (.+?), and (.+?) in the ratio N to N to N\. "
        r"A batch of this mix has N kilograms(?: of (.+?))?\.",
        story,
    )
    *names, a, b, c, amount, of = found.groups()
    shares = dict(zip(names, (int(a), int(b), int(c))))
    amount = int(amount.replace(",", ""))
    # The size of one part, found by trying every whole size.
    base = shares[of] if of else sum(shares.values())
    (part,) = [k for k in range(1, amount + 1) if base * k == amount]
    weights = sorted(value * part for value in shares.values())
    answers = {
        "How many more kilograms of the largest ingredient than of the smallest are in the "
        "batch?": weights[-1] - weights[0],
        "How many kilograms of the largest ingredient are in the batch?": weights[-1],
        "How many kilograms of the smallest ingredient are in the batch?": weights[0],
        "How many kilograms does the whole batch have?": sum(weights),
    }
    return Fraction(answers[question])


def _solve_together(story: str, question: str) -> Fraction:
    found = _match(
        r"(?:Printer|Pump) R (?:prints|moves) N [a-z ]+? in N minutes, and (?:printer|pump) S "
        r"(?:prints|moves) N [a-z]+ in N minutes\. Each works at a constant rate\. The two are "
        r"given a job of N [a-z]+\.",
        story,
    )
    r_count, a, s_count, b, job = map(_f, found.groups())
    if question != "Working at the same time, how many minutes do they need for the job?":
        raise ValueError(f"unknown question: {question!r}")
    # Over a shared time of a * b minutes, count what both make, then scale to the job.
    made = r_count * b + s_count * a
    return job * a * b / made


def _solve_speed(story: str, question: str) -> Fraction:
    if question != "What was the average speed for the whole trip, in the same units?":
        raise ValueError(f"unknown question: {question!r}")
    per = r"(?:miles|kilometers) per hour"
    by_distance = re.fullmatch(
        rf"A [a-z]+ [a-z]+ ({_NUMBER}) [a-z]+ at ({_NUMBER}) {per} and then ({_NUMBER}) [a-z]+ at "
        rf"({_NUMBER}) {per}\.",
        story,
    )
    if by_distance:
        d, v, e, w = map(_f, by_distance.groups())
        legs = [(v, d / v), (w, e / w)]
    else:
        timed = re.fullmatch(
            rf"A [a-z]+ [a-z]+ for ({_NUMBER}) hours at ({_NUMBER}) {per} and then for "
            rf"({_NUMBER}) hours at ({_NUMBER}) {per}\.",
            story,
        )
        if timed:
            s, v, t, w = map(_f, timed.groups())
        else:
            v, s, w, t = map(
                _f,
                re.fullmatch(
                    rf"A [a-z]+ [a-z]+ at ({_NUMBER}) {per} for ({_NUMBER}) hours? and then at "
                    rf"({_NUMBER}) {per} for ({_NUMBER}) hours?\.",
                    story,
                ).groups(),
            )
        legs = [(v, s), (w, t)]
    # The average is the one speed that covers both legs in the same total time: the speeds,
    # each weighted by its share of that time.
    time = sum(hours for _, hours in legs)
    return sum(speed * (hours / time) for speed, hours in legs)


def _solve_changed(story: str, question: str) -> Fraction:
    found = re.fullmatch(
        r"(?:An|A) [a-z ]+ has ([a-z]+) and ([a-z]+) in the ratio (\d+) to (\d+)\. After (\d+) "
        r"(more )?\1 are (?:brought in|taken away), and no \2 come or go, the ratio of \1 to \2 is "
        r"(\d+) to (\d+)\.",
        story,
    )
    moving, staying, a, b, step, more, p, q = found.groups()
    a, b, p, q = int(a), int(b), int(p), int(q)
    step = int(step) if more else -int(step)
    # Every whole number of the staying group, kept if both ratios come out whole.
    ((first, stay),) = [
        (Fraction(a * stay, b), stay)
        for stay in range(1, 5001)
        if stay % b == 0 and (a * stay // b + step) * q == p * stay
    ]
    answers = {
        "How many are there of the kind that did not change?": stay,
        "Of the kind that changed, how many were there before the change?": first,
        "Of the kind that changed, how many are there after the change?": first + step,
    }
    return Fraction(answers[question])


def solve_rates(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if "Each works at a constant rate." in story:
        key = _solve_together(story, question)
    elif "at a constant rate." in story:
        key = _solve_rate(story, question)
    elif " holds only " in story:
        key = _solve_ratio(story, question)
    elif " is made of " in story:
        key = _solve_mix(story, question)
    elif "for the whole trip" in question:
        key = _solve_speed(story, question)
    elif "in the ratio" in story:
        key = _solve_changed(story, question)
    else:
        raise ValueError(f"unknown question: {question!r}")
    return key


def _sizes(facts: str) -> dict[str, Fraction]:
    """The size of each unit named in the facts, in the smallest unit of its chain."""
    plurals = {
        "meter": "meters",
        "centimeter": "centimeters",
        "foot": "feet",
        "inch": "inches",
        "yard": "yards",
        "kilometer": "kilometers",
        "kilogram": "kilograms",
        "pound": "pounds",
        "gallon": "gallons",
        "hour": "hours",
        "day": "days",
        "gram": "grams",
        "cup": "cups",
        "ounce": "ounces",
        "second": "seconds",
    }
    single = {plural: one for one, plural in plurals.items()}
    links = []
    for fact in facts.split(";"):
        big, count, small = re.fullmatch(rf"\s*1 ([a-z]+) = ({_NUMBER}) ([a-z]+)", fact).groups()
        links.append((big, _f(count), single[small]))
    sizes: dict[str, Fraction] = {}
    for _ in links:
        for big, count, small in links:
            sizes.setdefault(small, Fraction(1))
            sizes[big] = count * sizes[small]
    for one, size in list(sizes.items()):
        sizes[plurals[one]] = size
    return sizes


def _named(facts: str) -> list[str]:
    """The plurals of the two units of a single printed fact."""
    (big, small) = re.fullmatch(rf"1 ([a-z]+) = {_NUMBER} ([a-z]+)", facts).groups()
    size = _sizes(facts)
    return [
        name
        for name in size
        if name.endswith("s") or name in ("feet", "inches")
        if size[name] in (size[big], size[small])
    ]


def _split_facts(story: str) -> tuple[str, str]:
    found = re.fullmatch(r"(.*) \((1 [^()]*)\)", story)
    return found[1], found[2]


def solve_units(q: Printed) -> Fraction:
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    text, facts = _split_facts(story)
    size = _sizes(facts)
    if question == "What is this measurement in the other unit?":
        given, unit = re.search(rf"({_NUMBER}) ([a-z]+)(?: of cider| long)?\.$", text).groups()
        (other,) = [name for name in _named(facts) if size[name] != size[unit]]
        return _f(given) * size[unit] / size[other]
    if found := re.fullmatch(r"What is this speed in ([a-z]+) per ([a-z]+)\?", question):
        given, length, time = re.search(
            rf"moves at ({_NUMBER}) ([a-z]+) per ([a-z]+)\.", text
        ).groups()
        goal, per = found.groups()
        return _f(given) * size[length] / size[time] * size[per] / size[goal]
    if found := re.fullmatch(r"How many ([a-z]+) per ([a-z]+) is this\?", question):
        given, volume, time = re.search(
            rf" ({_NUMBER}) ([a-z]+) of water per ([a-z]+)\.", text
        ).groups()
        goal, per = found.groups()
        return _f(given) * size[volume] / size[time] * size[per] / size[goal]
    if re.fullmatch(r"What is this (area|volume) in the other unit\?", question):
        given, word, unit = re.search(rf"of ({_NUMBER}) (square|cubic) ([a-z]+)\.$", text).groups()
        power = {"square": 2, "cubic": 3}[word]
        (other,) = [name for name in _named(facts) if size[name] != size[unit]]
        return _f(given) * size[unit] ** power / size[other] ** power
    if question.startswith("What is the cost, in dollars, of the "):
        price, priced, length, unit, width = re.search(
            r"costs \$(\d+) per square ([a-z]+)\. A (?:floor|wall) is a rectangle (\d+) ([a-z]+) "
            r"long and (\d+) [a-z]+ (?:wide|high)\.",
            text,
        ).groups()
        area = _f(length) * size[unit] * _f(width) * size[unit]
        return _f(price) * area / size[priced] ** 2
    if question == "What is the mass of the block, in kilograms?":
        density, volume = re.search(
            rf"density of (\d+) grams per cubic centimeter\. A block of it has a volume of "
            rf"({_NUMBER}) cubic meter\.",
            text,
        ).groups()
        cubic_cm = _f(volume) * (size["meter"] / size["centimeter"]) ** 3
        return _f(density) * cubic_cm * size["gram"] / size["kilogram"]
    raise ValueError(f"unknown question: {question!r}")


# -- machine checks of hand-written questions --------------------------------------


def _asked(q, pattern: str) -> re.Match:
    """The question line, which a check must recognize before it answers."""
    found = re.fullmatch(pattern, plain_text(q.stem[-1:]))
    if not found:
        raise ValueError("another question than the one this check answers")
    return found


def _rows(q) -> list[list[str]]:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    return rows


def _almonds(q) -> Fraction:
    """s01: every filled row must give one price, which then prices the missing weight."""
    _asked(q, r"What number belongs in place of the question mark\?")
    if "proportional" not in q.stem[0]["text"]:
        raise ValueError("the table is not said to be proportional")
    known = [(Fraction(w), Fraction(c)) for w, c in _rows(q) if c != "?"]
    (price,) = {c / w for w, c in known}
    (weight,) = [Fraction(w) for w, c in _rows(q) if c == "?"]
    return price * weight


def _pump(q) -> Fraction:
    """s02: the points of the description must lie on one line through 0, followed further."""
    (minutes,) = _asked(
        q,
        r"The pump goes on at the same rate\. How many liters will it have moved after (\d+) "
        r"minutes\?",
    ).groups()
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    points = [
        (int(a), int(b)) for a, b in re.findall(r"\((\d+), (\d+)\)", figure["long_description"])
    ]
    (rate,) = {Fraction(b, a) for a, b in points if a}
    if (0, 0) not in points:
        raise ValueError("the line does not start at nothing moved")
    return rate * int(minutes)


def _ferry(q) -> str:
    """s03: the one equation that gives every row of the table."""
    _asked(q, r"Which equation gives \\\(d\\\) in terms of \\\(t\\\)\?")
    rows = [(Fraction(t), Fraction(d)) for t, d in _rows(q)]

    def fits(content) -> bool:
        left, right = mathread.read_equation(formulas(content)[0])
        return all(left.exact(d=d) == right.exact(t=t) for t, d in rows)

    (found,) = [ident for ident, content in q.options.items() if fits(content)]
    return found


def _bed(q) -> Fraction:
    """s04: the drawn area cut into square inches, each of them a square of real feet."""
    scale, drawn = _asked(
        q,
        r"On a scale drawing of a park, 1 inch stands for (\d+) feet\. A flower bed covers "
        r"([\d.]+) square inches on the drawing\. What is the area of the real flower bed, in "
        r"square feet\?",
    ).groups()
    one_square = sum(1 for _ in range(int(scale)) for _ in range(int(scale)))
    return Fraction(drawn) * one_square


def _density_ratio(q) -> Fraction:
    """s05: a southern district of side 1 and 1000 residents, and a northern one built from it."""
    sides, people = re.search(
        r"Each side of the northern district is (\d+) times as long as a side of the southern "
        r"district, and the northern district has (\d+) times as many residents\.",
        q.stem[0]["text"],
    ).groups()
    _asked(
        q,
        r"The density of the northern district is what fraction of the density of the southern "
        r"district\?",
    )
    south = Fraction(1000, 1 * 1)
    north = Fraction(1000 * int(people), int(sides) * int(sides))
    return north / south


def _seed(q) -> str:
    """s06: each option at several areas against pounds counted from the printed rate."""
    _asked(q, r"Which expression gives the number of pounds of seed the field needs\?")
    pounds, per, feet = re.search(
        r"uses (\d+) pounds of grass seed for every (\d+) square feet .*\(1 yard = (\d+) feet\)",
        q.stem[0]["text"],
    ).groups()

    def right(content) -> bool:
        expr = mathread.read_expr(formulas(content)[0])
        return all(
            expr.exact(y=y) == Fraction(int(pounds), int(per)) * y * int(feet) ** 2
            for y in (1, 7, 250)
        )

    (found,) = [ident for ident, content in q.options.items() if right(content)]
    return found


CHECKS = {
    "s01": _almonds,
    "s02": _pump,
    "s03": _ferry,
    "s04": _bed,
    "s05": _density_ratio,
    "s06": _seed,
}


TEMPLATES = [
    Template(
        "t1", 1, ("easy", "medium", "hard"), draw_rates, solve_rates, est_seconds=75, author=AUTHOR
    ),
    Template(
        "t2", 1, ("easy", "medium", "hard"), draw_units, solve_units, est_seconds=70, author=AUTHOR
    ),
]
