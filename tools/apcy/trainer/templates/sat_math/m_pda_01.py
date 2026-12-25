r"""Ratios, rates, proportional relationships and units.

``t1`` asks about rates and ratios: a unit rate used forward or backward and a two-part ratio
(easy); a three-part ratio and two machines at work together (medium); an average speed over two
legs, a ratio that changes when one group does, and a rate with a letter in it (hard). ``t2`` asks
about units: one printed fact used either way, for an amount or for a rate (easy); a rate with two
units to change, as a number or as an expression, a square or cubic unit, or a wall to tile
(medium); and a price per square yard or a density whose quantities are printed in another unit
(hard).

``draw`` multiplies out from the unit rate or the share it chose. The solvers read the printed
sentences and go the other way: a proportion by cross products, a walk over every whole share for a
ratio, the pace of each leg for a speed, and for units the size of every unit in one smallest unit,
worked out from the printed facts alone.
"""

from __future__ import annotations

import re
from fractions import Fraction
from functools import partial
from math import gcd
from random import Random

from apcy.trainer import distract, mathread
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.sat_math._measure import SECONDS, drawn, exact_options, number, typed
from apcy.trainer.templates.sat_math._measure import match as _match
from apcy.trainer.templates.sat_math._measure import tex as _d
from apcy.trainer.templates.sat_math._measure import words as _n

SKILL = "sat-m-pda-01"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line


def _parts(count: int) -> str:
    return "1 part" if count == 1 else f"{count} parts"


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
    first, later = rng.sample(range(3, 13), 2)
    total, wanted = per * first, per * later
    story = f"{who} {does} {total} {things} in {first} minutes at a constant rate."
    noun, verb = things.split()[0], does.removesuffix("s")
    if rng.random() < 0.5:
        question = f"At this rate, how many {things} does it {verb} in {later} minutes?"
        slips = [
            (
                total + later - first,
                "The difference in minutes was used as a difference in the count. Each minute "
                f"counts for {per}, not 1.",
                "added-difference",
            ),
            (
                Fraction(total * first, later),
                "The ratio of the times was turned upside down. The count grows and shrinks "
                "with the time.",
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
        key = wanted
        steps = [
            paragraph("Find what happens in one minute first:"),
            math(rf"{total} \div {first} = {per}", display=True),
            math(rf"{per} \cdot {later} = {wanted}", display=True),
        ]
        identity = f"forward {per} {first} {later}"
    else:
        question = f"At this rate, how many minutes does it take to {verb} {wanted} {things}?"
        slips = [
            (
                first + wanted - total,
                "The difference in the count was used as a difference in minutes. A minute "
                f"counts for {per}, not 1.",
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
        key = later
        steps = [
            paragraph("Find what happens in one minute first:"),
            math(rf"{total} \div {first} = {per}", display=True),
            math(rf"{wanted} \div {per} = {later}", display=True),
        ]
        identity = f"backward {per} {first} {later}"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=identity,
    )


# (where, first kind, second kind, all of them)
PAIRS = (
    ("box", "black pens", "blue pens", "pens"),
    ("shelter", "cats", "dogs", "animals"),
    ("garden", "tulips", "daffodils", "flowers"),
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
        slips = [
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
        steps = [
            paragraph(f"The ratio has {a} + {b} = {a + b} equal parts, so one part is:"),
            math(rf"{total} \div {a + b} = {k}", display=True),
            paragraph(f"The group with {share} parts has:"),
            math(rf"{share} \cdot {k} = {key}", display=True),
        ]
    else:
        given = f"There are {first} {one} in the {place}."
        ask_total = rng.random() < 0.5
        # What the slip gives for the second kind; the question may ask for both kinds together.
        base = first if ask_total else 0
        slips = [
            (
                base + first + b - a,
                "The ratio compares by multiplying. Adding the difference does not keep it.",
                "added-difference",
            ),
            (
                base + Fraction(first * a, b),
                f"The ratio was turned round: {one} take {a} parts, not {b}.",
                "wrong-way",
            ),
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
            question = f"How many {two} are in the {place}?"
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
    return Draft(
        stem=[paragraph(f"{story} {given}"), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"ratio {sorted((a, b))} {k} {question}"
        if "larger" in question or "smaller" in question
        else f"ratio {a} {b} {k} {question}",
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
        answer=typed(key, slips),
        explanation=steps,
        identity=f"mix {ask} {sorted(shares)} {k} {key}",
    )


# (two workers, what they do, what is counted)
TEAMS = (
    ("Printer R", "printer S", "prints", "pages"),
    ("Pump R", "pump S", "moves", "gallons of water"),
)


def _together(rng: Random) -> Draft:
    one, two, does, things = rng.choice(TEAMS)
    lower = one[0].lower() + one[1:]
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
            None,
        ),
        (
            Fraction(2 * job, r + s),
            "The two rates were averaged. Working at once, their rates add.",
            None,
        ),
        (Fraction(job, r), f"This is the time for {lower} alone.", None),
        (Fraction(job, s), f"This is the time for {two} alone.", None),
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
        answer=typed(minutes, slips),
        explanation=[
            paragraph(f"Each minute, {lower} {does} {r} and {two} {does} {s}. Rates add:"),
            math(rf"{r} + {s} = {r + s}", display=True),
            math(rf"{job} \div {r + s} = {minutes}", display=True),
        ],
        identity=f"together {sorted((r, s))} {minutes}",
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
            paragraph(f"What was the average speed for the whole trip, in {per}?"),
        ],
        answer=typed(average, slips),
        explanation=[
            paragraph(f"{first} Divide all the distance by all the time:"),
            math(rf"\frac{{{d} + {e}}}{{{s} + {t}}} = {_d(average)}", display=True),
        ],
        identity=f"speed {v} {w} {s} {t} {by_distance}",
    )


# (where, the group that changes, the group that stays, which count is asked, the question). Each
# place has one question, so that it can name the group and still cost one blind solve.
GROUPS = (
    ("An animal shelter", "cats", "dogs", "first", "How many cats were there before the change?"),
    ("A library cart", "novels", "atlases", "stay", "How many atlases are on the cart?"),
    ("A plant stand", "ferns", "cactuses", "now", "How many ferns are there after the change?"),
)


def _changed(rng: Random) -> Draft:
    where, moving, staying, ask, question = rng.choice(GROUPS)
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
    keys = {"stay": b * k, "first": a * k, "now": now}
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
                None,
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
        answer=typed(key, slips),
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
        identity=f"changed {a} {b} {step} {p} {q} {ask}",
    )


# (the small unit of time, the large one, its letter)
# (the unit of the stated rate, the unit asked for): each a factor of 60 apart
SPANS = (("seconds", "minutes"), ("minutes", "hours"), ("minutes", "seconds"), ("hours", "minutes"))
TIMES = {"seconds": 1, "minutes": 60, "hours": 3600}


def _letters(rng: Random) -> Draft:
    """A rate with a letter in it, asked in another unit of time: the count after a time, or the
    time for a count. The four options are the rate either way up, times 60 or over 60.

    The other unit is larger or smaller, and the letter is always x, so that the question alone
    decides both halves of the options."""
    given, asked = rng.choice(SPANS)
    finer = TIMES[asked] < TIMES[given]
    every = rng.choice((7, 11, 13, 17, 19, 23))  # shares no factor with 60
    one, goal = given.removesuffix("s"), asked.removesuffix("s")
    story = rf"A machine makes \(p\) parts every {every} {given} at a constant rate."
    change = (
        f"There are 60 {asked} in each {one}" if finer else f"There are 60 {given} in each {goal}"
    )
    if rng.random() < 0.5:
        question = (
            rf"At this rate, which expression gives the number of parts it makes in "
            rf"\(x\) {asked}?"
        )
        time, turned_time = (r"\frac{x}{60}", "60x") if finer else ("60x", r"\frac{x}{60}")
        key = rf"\frac{{p}}{{{every}}} \cdot {time}"
        right = f"{change}, and the rate is p over {every} parts for each {one}."
        upside = f"The rate is upside down: {every} over p is the number of {given} for one part."
        wrong = [
            (
                rf"\frac{{p}}{{{every}}} \cdot {turned_time}",
                f"The time was converted the wrong way. {change}.",
                "one-unit",
            ),
            (rf"\frac{{{every}}}{{p}} \cdot {time}", upside, "wrong-way"),
            (
                rf"\frac{{{every}}}{{p}} \cdot {turned_time}",
                "The rate is upside down, and the time was converted the wrong way.",
                "wrong-way",
            ),
        ]
        steps = [
            paragraph(
                rf"It makes \(\frac{{p}}{{{every}}}\) parts each {one}. {change}, so \(x\) "
                rf"{asked} are \({time}\) {given}:"
            ),
            math(key, display=True),
        ]
        kind = "count"
    else:
        question = (
            rf"At this rate, which expression gives the number of {asked} it takes to make "
            r"\(x\) parts?"
        )
        right_way, wrong_way = ("60x", r"\frac{x}{60}") if finer else (r"\frac{x}{60}", "60x")
        key = rf"\frac{{{every}}}{{p}} \cdot {right_way}"
        right = f"It takes {every} over p {given} for each part. {change}."
        upside = (
            f"The rate is upside down: p over {every} is parts for each {one}, so x is divided by "
            "it."
        )
        wrong = [
            (
                rf"\frac{{{every}}}{{p}} \cdot {wrong_way}",
                f"The {given} were turned into {asked} the wrong way. {change}.",
                "one-unit",
            ),
            (rf"\frac{{p}}{{{every}}} \cdot {right_way}", upside, "wrong-way"),
            (
                rf"\frac{{p}}{{{every}}} \cdot {wrong_way}",
                "The rate is upside down, and the time was converted the wrong way.",
                "wrong-way",
            ),
        ]
        steps = [
            paragraph(
                rf"One part takes \(\frac{{{every}}}{{p}}\) {given}, so \(x\) parts take "
                rf"\(\frac{{{every}x}}{{p}}\) {given}. {change}:"
            ),
            math(
                rf"\frac{{{every}x}}{{p}} " + (r"\cdot" if finer else r"\div") + " 60",
                display=True,
            ),
        ]
        kind = "time"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(key),
            [(math(value), feedback, trap) for value, feedback, trap in wrong],
            why=right,
            show=lambda block: [block],
        ),
        explanation=steps,
        identity=f"letters {every} {given} {asked} {kind}",
    )


T1 = {
    "easy": (_rate, _ratio),
    "medium": (_three, _together),
    "hard": (_speed, _changed, _letters),
}


def draw_rates(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2: units ----------------------------------------------------------------------

# (the sentence, the larger unit, its plural, the smaller unit, how many)
SINGLE = (
    ("A roll of ribbon is {} long.", "yard", "yards", "feet", 3),
    ("A shelf is {} long.", "foot", "feet", "inches", 12),
    ("A parcel has a mass of {}.", "kilogram", "kilograms", "grams", 1000),
    ("A sack of flour weighs {}.", "pound", "pounds", "ounces", 16),
    ("A keg holds {} of cider.", "gallon", "gallons", "cups", 16),
)


def _one_fact(rng: Random) -> Draft:
    text, big, bigs, small, f = rng.choice(SINGLE)
    down = rng.random() < 0.5  # from the larger unit to the smaller
    count = Fraction(rng.randint(3, 12 if big == "foot" else 40))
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
            paragraph(f"What is this measurement in {goal}?"),
        ],
        answer=typed(key, slips, minimum=1),
        explanation=[
            paragraph(
                f"Each {big} holds {f:,} {small}, so the number of {goal} is "
                f"{'larger' if down else 'smaller'}. {how} by {f:,}:"
            ),
            math(rf"{_d(given)} {op} {f} = {_d(key)}", display=True),
        ],
        identity=f"fact {f} {count} {down}",
    )


# (the sentence, what the rate counts, the larger unit, the smaller, its plural, how many, and the
# least and most for one of the smaller)
PRICED = (
    ("Ribbon costs {} dollars per {}.", "dollars", "yard", "foot", "feet", 3, 2, 9),
    ("Cider costs {} dollars per {}.", "dollars", "gallon", "cup", "cups", 16, 1, 3),
    (
        "Copper wire has a mass of {} grams per {}.",
        "grams",
        "meter",
        "centimeter",
        "centimeters",
        100,
        2,
        9,
    ),
    ("A tap drips {} milliliters per {}.", "milliliters", "hour", "minute", "minutes", 60, 3, 40),
)


def _per_unit(rng: Random) -> Draft:
    text, counted, big, small, smalls, f, low, high = rng.choice(PRICED)
    each = rng.randint(low, high)
    up = rng.random() < 0.5  # given for one of the smaller, asked for one of the larger
    given, key = (each, each * f) if up else (each * f, each)
    one, goal = (small, big) if up else (big, small)
    slips = [
        (
            Fraction(given, f) if up else given * f,
            f"{'Divided' if up else 'Multiplied'} the wrong way: a {big} holds {f} {smalls}, so "
            f"there are {'more' if up else 'fewer'} {counted} for each {goal} than for each {one}.",
            "wrong-way",
        ),
        (
            given + f,
            f"One {big} is {f} times one {small}. The {f} multiplies or divides; it is not added.",
            None,
        ),
    ]
    return Draft(
        stem=[
            paragraph(f"{text.format(f'{given:,}', one)} (1 {big} = {f} {smalls})"),
            paragraph(f"What is this rate in {counted} per {goal}?"),
        ],
        answer=typed(key, slips, minimum=1),
        explanation=[
            paragraph(
                f"One {big} is {f} {smalls}, so the number of {counted} for one {big} is {f} "
                f"times the number for one {small}:"
            ),
            math(
                rf"{each} \cdot {f} = {key}" if up else rf"{given} \div {f} = {key}", display=True
            ),
        ],
        identity=f"per {f} {each} {up}",
    )


# (the thing, its slowest and fastest likely speed in meters per second)
MOVERS = (("A train", 10, 45), ("A car", 8, 35), ("A drone", 4, 20), ("A cyclist", 4, 12))


def _speed_units(rng: Random) -> Draft:
    to_seconds = rng.random() < 0.5
    thing, slow, fast = rng.choice(MOVERS)
    ms = rng.randint(slow, fast)
    kmh = Fraction(ms * 18, 5)
    if to_seconds and kmh.denominator != 1:
        raise Reject("a whole number of kilometers per hour")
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
        answer=typed(key, slips),
        explanation=steps,
        identity=f"speed {ms} {to_seconds}",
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
        answer=typed(key, slips),
        explanation=steps,
        identity=f"flow {cups} {up}",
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
            step(given, 2 * f),
            f"The {f} was doubled. It has to appear twice as a factor, not be multiplied by 2.",
            "one-unit",
        )
        if power == 2
        else (
            step(given, f**2),
            f"This uses {f**2}, the factor for an area. A cubic {big} holds {f} times {f} times "
            f"{f} cubic {smalls}.",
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
            paragraph(f"What is this {measure} in {word} {smalls if down else bigs}?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"A {word} {big} is {f} {smalls} along every "
                f"{'side' if power == 2 else 'edge'}, so it holds"
            ),
            math(f"{product} = {f**power}", display=True),
            paragraph(f"{word} {smalls}."),
            math(rf"{_d(given)} {op} {f**power} = {_d(key)}", display=True),
        ],
        identity=f"power {f} {power} {count} {down}",
    )


def _cost(rng: Random, carpet: bool) -> Draft:
    """Carpet priced by the square yard on a floor in feet, or tile priced by the square foot on a
    wall in yards."""
    if carpet:
        price = rng.randint(12, 48)
        width, length = sorted(rng.sample(range(7, 25), 2))
        yards = Fraction(length * width, 9)
        if yards.denominator != 1:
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
        answer=typed(key, slips),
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
        identity=f"density {density} {thousandths}",
        answer=typed(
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


# The units of the two chains: (larger, smaller, their plurals, how many).
UNITS = {
    "volume": ("gallon", "cup", "gallons", "cups", 16),
    "length": ("kilometer", "meter", "kilometers", "meters", 1000),
    "days": ("day", "hour", "days", "hours", 24),
    "seconds": ("hour", "second", "hours", "seconds", 3600),
}
# For each way the two conversions can go (times for the amount, times for the time):
# (sentence, what is measured, unit of time, its least and most likely number)
RATED = {
    (True, False): (
        ("A pump moves {} gallons of water per day.", "volume", "days", 15, 95),
        ("A train travels at {} kilometers per hour.", "length", "seconds", 40, 160),
    ),
    (False, True): (
        ("A drip line gives out {} cups of water per hour.", "volume", "days", 3, 45),
        ("A drone flies at {} meters per second.", "length", "seconds", 4, 19),
    ),
    (True, True): (
        ("A filter cleans {} gallons of water per hour.", "volume", "days", 25, 95),
        ("A satellite moves at {} kilometers per second.", "length", "seconds", 3, 9),
    ),
    (False, False): (
        ("A kitchen uses {} cups of water per day.", "volume", "days", 90, 900),
        ("A drilling machine advances {} meters per hour.", "length", "seconds", 3, 45),
    ),
}


def _built_rate(n: int, p: int, q: int, amount: bool, time: bool) -> str:
    """``n`` with ``p`` and ``q`` each as a factor or a divisor."""
    times = {True: r"\cdot", False: r"\div"}
    return f"{n} {times[amount]} {p} {times[time]} {q}"


def _a(unit: str) -> str:
    """The unit with its article: an hour, a day."""
    return f"{'an' if unit == 'hour' else 'a'} {unit}"


def _express(rng: Random) -> Draft:
    amount, time = rng.random() < 0.5, rng.random() < 0.5  # the key multiplies by these
    text, measured, span, low, high = rng.choice(RATED[amount, time])
    big, small, bigs, smalls, p = UNITS[measured]
    long, short, longs, shorts, q = UNITS[span]
    n = rng.randint(low, high)
    to_amount = smalls if amount else bigs
    # Times for the time: the rate is wanted for the longer unit.
    to_time, from_time = (long, short) if time else (short, long)
    for_amount = f"{_a(big)} holds {p:,} {smalls}, so {'multiply' if amount else 'divide'} by {p:,}"
    for_time = f"{_a(long)} holds {q:,} {shorts}, so {'multiply' if time else 'divide'} by {q:,}"
    wrong = [
        (
            _built_rate(n, p, q, not amount, time),
            f"The {bigs} and {smalls} are converted the wrong way: {for_amount}.",
            "wrong-way",
        ),
        (
            _built_rate(n, p, q, amount, not time),
            f"The {longs} and {shorts} are converted the wrong way: {for_time}.",
            "wrong-way",
        ),
        (
            _built_rate(n, p, q, not amount, not time),
            "Both conversions are the wrong way round.",
            "wrong-way",
        ),
    ]
    key = _built_rate(n, p, q, amount, time)
    return Draft(
        stem=[
            paragraph(
                f"{text.format(n)} The rate is wanted in {to_amount} per {to_time}. "
                f"(1 {big} = {p:,} {smalls}; 1 {long} = {q:,} {shorts})"
            ),
            paragraph("Which expression gives the rate in the units wanted?"),
        ],
        answer=distract.choices(
            math(key),
            [(math(value), feedback, trap) for value, feedback, trap in wrong],
            why=f"Both conversions go the right way: {for_amount}; {for_time}.",
            show=lambda block: [block],
        ),
        explanation=[
            paragraph(
                f"Change one unit at a time. For the amount, {for_amount}. For the time, the rate "
                f"goes from per {from_time} to per {to_time}: {for_time}."
            ),
            math(key, display=True),
        ],
        identity=f"express {measured} {span} {amount} {time} {n}",
    )


T2 = {
    "easy": (_one_fact, _per_unit),
    "medium": (_speed_units, _flow_units, _powers, partial(_cost, carpet=False), _express),
    "hard": (partial(_cost, carpet=True), _density),
}


def draw_units(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------

_NUMBER = r"[\d,]+(?:\.\d+)?"
_f = number


def _solve_rate(story: str, question: str) -> Fraction:
    found = _match(
        r"A [a-z ]+? (moves|fills|prints|bakes) N ([a-z ]+?) in N minutes at a constant rate\.",
        story,
    )
    does, total, things, first = found.groups()
    total, first = _f(total), _f(first)
    verb, things = does.removesuffix("s"), re.escape(things)
    forward = re.fullmatch(
        rf"At this rate, how many {things} does it {verb} in ({_NUMBER}) minutes\?", question
    )
    if forward:
        return total * _f(forward[1]) / first  # total : first = x : later
    wanted = re.fullmatch(
        rf"At this rate, how many minutes does it take to {verb} ({_NUMBER}) {things}\?", question
    )
    if not wanted:
        raise ValueError(f"unknown question: {question!r}")
    return first * _f(wanted[1]) / total


def _solve_ratio(story: str, question: str) -> Fraction:
    found = _match(
        r"A ([a-z]+) holds only (.+?) and (.+?)\. The ratio of \2 to \3 is N to N\. "
        r"There are N (.+?) in the \1\.",
        story,
    )
    place, one, two, a, b, given, what = found.groups()
    a, b, given = int(a), int(b), int(given)
    together = {"box": "pens", "shelter": "animals", "garden": "flowers"}[place]
    if what not in (one, two, together):
        raise ValueError(f"{what!r} is none of the things in the {place}")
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
    }
    if what != together:
        other = two if what == one else one
        answers[f"How many {other} are in the {place}?"] = second if what == one else first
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
        r"P(rinter|ump) R (prints|moves) N ([a-z]+)(?: of water)? in N minutes, and p\1 S "
        r"\2 N \4 in N minutes\. Each works at a constant rate\. The two are given a job of "
        r"N \4\.",
        story,
    )
    r_count, a, s_count, b, job = (_f(found[i]) for i in (3, 5, 6, 7, 8))
    if question != "Working at the same time, how many minutes do they need for the job?":
        raise ValueError(f"unknown question: {question!r}")
    # Over a shared time of a * b minutes, count what both make, then scale to the job.
    made = r_count * b + s_count * a
    return job * a * b / made


def _solve_speed(story: str, question: str) -> Fraction:
    asked = re.fullmatch(
        r"What was the average speed for the whole trip, in (miles|kilometers) per hour\?", question
    )
    if not asked:
        raise ValueError(f"unknown question: {question!r}")
    unit = asked[1]  # and every distance and speed has to be in it
    per = f"{unit} per hour"
    by_distance = re.fullmatch(
        rf"A [a-z]+ [a-z]+ ({_NUMBER}) {unit} at ({_NUMBER}) {per} and then ({_NUMBER}) {unit} at "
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
        r"(?:An|A) [a-z ]+ has ([a-z]+) and ([a-z]+) in the ratio (\d+) to (\d+)\. After "
        r"(?:(\d+) more \1 are brought in|(\d+) \1 are taken away), and no \2 come or go, the "
        r"ratio of \1 to \2 is (\d+) to (\d+)\.",
        story,
    )
    moving, staying, a, b, came, left, p, q = found.groups()
    a, b, p, q = int(a), int(b), int(p), int(q)
    step = int(came) if came else -int(left)
    # Every whole number of the staying group, kept if both ratios come out whole.
    ((first, stay),) = [
        (Fraction(a * stay, b), stay)
        for stay in range(1, 5001)
        if stay % b == 0 and (a * stay // b + step) * q == p * stay
    ]
    answers = {
        f"How many {moving} were there before the change?": first,
        f"How many {staying} are on the cart?": stay,
        f"How many {moving} are there after the change?": first + step,
    }
    return Fraction(answers[question])


def _solve_letters(q: Printed, story: str, question: str) -> list[str]:
    every, given = _match(
        r"A machine makes \\\(p\\\) parts every (\d+) (seconds|minutes|hours) at a constant rate\.",
        story,
    ).groups()
    every = int(every)
    counted = re.fullmatch(
        r"At this rate, which expression gives the number of parts it makes in "
        r"\\\(x\\\) (seconds|minutes|hours)\?",
        question,
    )
    if counted:
        asked = counted[1]
    else:
        asked = _match(
            r"At this rate, which expression gives the number of (seconds|minutes|hours) it "
            r"takes to make \\\(x\\\) parts\?",
            question,
        )[1]
    units = {"seconds": 1, "minutes": 60, "hours": 3600}
    size = Fraction(units[asked], units[given])  # one asked unit, counted in given units
    if size not in (60, Fraction(1, 60)):
        raise ValueError("units that are not next to each other")
    points = [{"p": p, "x": x} for p, x in ((3, 2), (5, 7), (11, 13))]

    def wanted(at):
        if counted:  # the stretches of `every` given units that fit in x asked units
            return at["p"] * (at["x"] * size / every)
        return Fraction(at["x"], at["p"]) * every / size

    def fits(formula: str) -> bool:
        expr = mathread.read_expr(formula)
        return all(
            expr.exact(**{name: at[name] for name in expr.variables}) == wanted(at) for at in points
        )

    return exact_options(q, fits)


def solve_rates(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if " parts every " in story:
        return _solve_letters(q, story, question)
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


PLURALS = {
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
    "minute": "minutes",
}


def _sizes(facts: str) -> dict[str, Fraction]:
    """The size of each unit named in the facts, in the smallest unit of its chain."""
    single = {plural: one for one, plural in PLURALS.items()}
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
        sizes[PLURALS[one]] = size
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


def _kinds(facts: str) -> dict[str, int]:
    """Which units the facts link: one number for all the units of one kind of measure."""
    kind: dict[str, int] = {}
    for index, fact in enumerate(facts.split(";")):
        big, small = re.fullmatch(rf"\s*1 ([a-z]+) = {_NUMBER} ([a-z]+)", fact).groups()
        small = next(one for one, plural in PLURALS.items() if small == plural)
        found = {kind[name] for name in (big, small) if name in kind}
        group = min(found, default=index)
        kind = {name: group if value in found else value for name, value in kind.items()}
        for name in (big, small):
            kind[name] = kind[PLURALS[name]] = group
    return kind


def _alike(facts: str, *pairs: tuple[str, str]) -> None:
    """Each pair of units must measure the same kind of thing."""
    kind = _kinds(facts)
    for one, other in pairs:
        if kind[one] != kind[other]:
            raise ValueError(f"{one} cannot be changed into {other}")


def _split_facts(story: str) -> tuple[str, str]:
    found = re.fullmatch(r"(.*) \((1 [^()]*)\)", story)
    return found[1], found[2]


def _solve_express(text: str, facts: str) -> Fraction:
    n, amount, time, to_amount, to_time = _match(
        r"A [a-z ]+? (?:moves|gives out|travels at|flies at|cleans|moves at|uses|advances) N "
        r"([a-z]+)(?: of water)? per ([a-z]+)\. The rate is wanted in ([a-z]+) per ([a-z]+)\.",
        text,
    ).groups()
    size = _sizes(facts)
    _alike(facts, (amount, to_amount), (time, to_time))
    if _kinds(facts)[amount] == _kinds(facts)[time]:
        raise ValueError("an amount per time of the same kind")
    return _f(n) * size[amount] / size[to_amount] * size[to_time] / size[time]


def solve_units(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    text, facts = _split_facts(story)
    size = _sizes(facts)
    if found := re.fullmatch(r"What is this rate in ([a-z]+) per ([a-z]+)\?", question):
        given, counted, one = _match(
            r"(?:Ribbon costs|Cider costs|Copper wire has a mass of|A tap drips) N "
            r"(dollars|grams|milliliters) per ([a-z]+)\.",
            text,
        ).groups()
        wanted, goal = found.groups()
        _alike(facts, (one, goal))
        if wanted != counted or size[goal] == size[one]:
            raise ValueError("another rate")
        return _f(given) * size[goal] / size[one]
    if question == "Which expression gives the rate in the units wanted?":
        return _solve_express(text, facts)
    if found := re.fullmatch(r"What is this measurement in ([a-z]+)\?", question):
        given, unit = _match(
            r"A [a-z ]+? (?:is|has a mass of|weighs|holds) N ([a-z]+)(?: of cider| long)?\.", text
        ).groups()
        other = found[1]
        _alike(facts, (unit, other))
        if size[other] == size[unit]:
            raise ValueError("the same unit")
        return _f(given) * size[unit] / size[other]
    if found := re.fullmatch(r"What is this speed in ([a-z]+) per ([a-z]+)\?", question):
        given, length, time = _match(r"A [a-z]+ moves at N ([a-z]+) per ([a-z]+)\.", text).groups()
        goal, per = found.groups()
        _alike(facts, (length, goal), (time, per))
        return _f(given) * size[length] / size[time] * size[per] / size[goal]
    if found := re.fullmatch(r"How many ([a-z]+) per ([a-z]+) is this\?", question):
        given, volume, time = _match(r"A [a-z ]+ N ([a-z]+) of water per ([a-z]+)\.", text).groups()
        goal, per = found.groups()
        _alike(facts, (volume, goal), (time, per))
        return _f(given) * size[volume] / size[time] * size[per] / size[goal]
    if found := re.fullmatch(r"What is this (area|volume) in (square|cubic) ([a-z]+)\?", question):
        word, power = {"area": ("square", 2), "volume": ("cubic", 3)}[found[1]]
        article = {"area": "an", "volume": "a"}[found[1]]
        given, unit = _match(
            rf"A [a-z ]+ has {article} {found[1]} of N {word} ([a-z]+)\.", text
        ).groups()
        other = found[3]
        _alike(facts, (unit, other))
        if found[2] != word or size[other] == size[unit]:
            raise ValueError("another unit asked")
        return _f(given) * size[unit] ** power / size[other] ** power
    if found := re.fullmatch(
        r"What is the cost, in dollars, of the (carpet|tile) that covers the (floor|wall) "
        r"exactly\?",
        question,
    ):
        price, priced, length, unit, width, other = _match(
            rf"{found[1].capitalize()} costs \$N per square ([a-z]+)\. A {found[2]} is a rectangle "
            r"N ([a-z]+) long and N ([a-z]+) (?:wide|high)\.",
            text,
        ).groups()
        _alike(facts, (unit, other), (unit, priced))
        area = _f(length) * size[unit] * _f(width) * size[other]
        return _f(price) * area / size[priced] ** 2
    if question == "What is the mass of the block, in kilograms?":
        density, volume = _match(
            r"An? [a-z]+ has a density of N grams per cubic centimeter\. A block of it has a "
            r"volume of N cubic meter\.",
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
    _match(r"At a market, the cost of almonds is proportional to their weight\.", q.stem[0]["text"])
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
    sides, people = _match(
        r"Two districts are squares\. Each side of the northern district is N times as long as a "
        r"side of the southern district, and the northern district has N times as many residents\. "
        r"The population density of a district is its residents per square kilometer\.",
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
    pounds, per, feet = _match(
        r"A groundskeeper uses N pounds of grass seed for every N square feet of ground\. A field "
        r"has an area of \\\(y\\\) square yards\. \(1 yard = N feet\)",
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


def _kept(q) -> Fraction:
    """s07: the water that keeps the ratio, for two sizes of the usual batch."""
    flour, water, less = map(
        int,
        _match(
            r"A bakery keeps the ratio of flour to water in its dough at N to N, by weight\. For "
            r"one order it uses N% less flour than in its usual batch\.",
            q.stem[0]["text"],
        ).groups(),
    )
    _asked(
        q,
        r"The water in the order must be how many times the water in the usual batch\?",
    )
    found = set()
    for usual in (10, 35):
        before = Fraction(usual * water, flour)
        after = Fraction((usual - usual * Fraction(less, 100)) * water, flour)
        found.add(after / before)
    (answer,) = found
    return answer


CHECKS = {
    "s01": _almonds,
    "s02": _pump,
    "s03": _ferry,
    "s04": _bed,
    "s05": _density_ratio,
    "s06": _seed,
    "s07": _kept,
}


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_rates,
        solve_rates,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_units,
        solve_units,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
