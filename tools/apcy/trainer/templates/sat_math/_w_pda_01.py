"""Machine checks of the hand-written questions of sat-m-pda-01 added for issue #621.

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
        "Horizontal axis: Time (hours). Vertical axis: Filament used (grams). Printer A by "
        "time (hours): #: #; #: #; #: #; #: #; #: #. Printer B by time (hours): #: #; #: "
        "#; #: #; #: #; #: #.",
        "Each printer works at a constant rate. How many more grams of filament does "
        "printer A use each hour than printer B?",
    )

    def rate(values):
        hours, grams = values[::2], values[1::2]
        (found,) = {(g - grams[0]) / (h - hours[0]) for h, g in zip(hours[1:], grams[1:])}
        return found

    return rate(n[:10]) - rate(n[10:])


def _s09(q):
    n = says(
        q,
        "Bottle | Size (fluid ounces) | Price (dollars) / A | # | # / B | # | # / C | # | "
        "# / D | # | #",
        "Which bottle of shampoo costs the least for each fluid ounce?",
    )
    rows = [n[i : i + 2] for i in range(0, 8, 2)]
    unit = {f"Bottle {name}": price / size for name, (size, price) in zip("ABCD", rows)}
    best = min(unit, key=unit.get)
    return choose(q, lambda c: text(c) == best)


def _s10(q):
    n = says(
        q,
        "A piece of granite has a mass of # grams. Granite has a density of # grams per "
        "cubic centimeter. (Density is mass divided by volume.)",
        "What is the volume of the piece, in cubic centimeters?",
    )
    return walk(lambda v: float(n[1]) * v - float(n[0]), 0, 10_000)


def _s11(q):
    n = says(
        q,
        "The number of liters of maple sap needed to make syrup is proportional to the "
        "number of liters of syrup made. Making # liters of syrup takes # liters of sap.",
        "Which equation gives the number of liters of sap, \\(s\\), needed to make \\(m\\) "
        "liters of syrup?",
    )
    made, sap = n[0], n[1]
    m = Fraction(7)

    def right(c):
        return read_expr(formulas(c)[0].removeprefix("s = ")).exact(m=m) == sap * m / made

    return choose(q, right)


def _s12(q):
    n = says(
        q,
        "The labelled points are A, B, C and D. The segments form the closed outline ABCD. "
        "Segment AB is labelled #. Segment BC is labelled #. Segment CD has no label. "
        "Segment DA has no label.",
        "The lengths on the plan are in centimeters, and # centimeter stands for # meters. "
        "What is the perimeter of the room itself, in meters?",
    )
    return 2 * (n[0] + n[1]) * n[-1] / n[-2]


def _s13(q):
    n = says(
        q,
        "(# kilometer = # meters; # hour = # minutes; # minute = # seconds)",
        "Which of these speeds is the greatest?",
    )
    units = {"meters": 1, "kilometers": n[1], "second": 1, "minute": n[5], "hour": n[3] * n[5]}

    def speed(c):
        number, length, _, time = text(c).split()
        return Fraction(number) * units[length] / units[time]

    top = max(speed(c) for c in q.options.values())
    return choose(q, lambda c: speed(c) == top)


def _s14(q):
    n = says(
        q,
        "Hours | Rink A | Rink B | Rink C | Rink D / # | # | # | # | # / # | # | # | # | # "
        "/ # | # | # | # | #",
        "The table gives the cost, in dollars, of skating at four rinks. At which rink is "
        "the cost proportional to the number of hours?",
    )
    rows = [n[i : i + 5] for i in range(0, 15, 5)]
    rates = {name: {r[place] / r[0] for r in rows} for place, name in enumerate("ABCD", 1)}
    (kept,) = [name for name, found in rates.items() if len(found) == 1]
    return choose(q, lambda c: text(c) == f"Rink {kept}")


def _s15(q):
    n = says(
        q,
        "Horizontal axis: Sample. Vertical axis: Mass (grams). Mass by sample: P: #; Q: #; "
        "R: #; S: #.",
        "Sample | Volume (cubic centimeters) / P | # / Q | # / R | # / S | #",
        "Density is mass divided by volume. Which sample has the greatest density?",
    )
    masses, volumes = n[:4], n[4:]
    dense = {f"Sample {s}": m / v for s, m, v in zip("PQRS", masses, volumes)}
    return choose(q, lambda c: dense[text(c)] == max(dense.values()))


def _s16(q):
    n = says(
        q,
        "A van uses # liters of fuel for each # kilometers it drives. Fuel costs $# per liter.",
        "What is the cost, in dollars, of the fuel for a trip of # kilometers?",
    )
    return n[3] / (n[1] / n[0]) * n[2]


def _s17(q):
    n = says(
        q,
        "A veterinarian gives a dog # milligrams of a medicine each day for each kilogram "
        "of its body mass, split into # equal doses. The dog weighs # pounds. (# kilogram "
        "= # pounds)",
        "How many milligrams are in one dose?",
    )
    return n[0] * (n[2] * n[3] / n[4]) / n[1]


def _s18(q):
    n = says(
        q,
        "Two gears turn each other. In the same time, the same number of teeth of each "
        "gear passes the point where they meet.",
        "Gear | Number of teeth / P | # / Q | #",
        "How many full turns does gear Q make while gear P makes # full turns?",
    )
    return walk(lambda turns: float(n[1]) * turns - float(n[0] * n[2]), 0, 10_000)


def _s19(q):
    n = says(
        q,
        "In a band, the ratio of clarinet players to trumpet players is # to #, and the "
        "ratio of trumpet players to drummers is # to #.",
        "The number of clarinet players is how many times the number of drummers?",
    )
    a, b, c, d = n
    drummers = d * b
    return (a * c) / drummers


def _s20(q):
    n = says(
        q,
        "Horizontal axis: Time (minutes). Vertical axis: Distance traveled (km). Distance "
        "by time (minutes): #: #; #: #; #: #; #: #; #: #; #: #.",
        "The courier stopped for a while during the trip. What was the courier's average "
        "speed, in kilometers per hour, over the time the courier was moving?",
    )
    times, places = n[0:12:2], n[1:12:2]
    steps = [(t1 - t0, d1 - d0) for t0, t1, d0, d1 in zip(times, times[1:], places, places[1:])]
    minutes = sum(t for t, d in steps if d)
    return sum(d for _, d in steps) / minutes * 60


def _s21(q):
    n = says(
        q,
        "At a constant speed of # kilometers per hour, a drive takes \\(t\\) minutes.",
        "Which expression gives the number of minutes the same drive takes at a constant "
        "speed of # kilometers per hour?",
    )
    slow, fast = n
    return same_as(q, lambda t: slow * t / fast, "t")


def _s22(q):
    n = says(
        q,
        "Amount | Is worth / # US dollar | # Swiss franc / # Swiss franc | # Japanese yen",
        "At these rates, how many US dollars are # Japanese yen worth?",
    )
    dollar, francs, franc, yen, asked = n
    return walk(lambda usd: usd * float(francs / dollar * yen / franc) - float(asked), 0, 1_000_000)


def _s23(q):
    n = says(
        q,
        "In solution A the ratio of salt to water by mass is # to #, and in solution B it "
        "is # to #. A cook mixes # grams of solution A with # grams of solution B.",
        "In the mixture, the mass of water is how many times the mass of salt?",
    )
    a_salt, a_water, b_salt, b_water, a_mass, b_mass = n
    salt = a_mass * a_salt / (a_salt + a_water) + b_mass * b_salt / (b_salt + b_water)
    return (a_mass + b_mass - salt) / salt


def _s24(q):
    n = says(
        q,
        "A town covers # square miles and has # residents per square mile. It takes in a "
        "neighboring area of # square miles with # residents per square mile.",
        "How many residents per square mile does the town have after that?",
    )
    a, d, b, e = n
    people = walk(lambda p: p - float(a * d + b * e), 0, 10_000_000)
    return exact(people / float(a + b))


def _s25(q):
    n = says(
        q,
        "A solid model of a statue is # centimeters tall and has a mass of # kilograms. "
        "The statue itself is # meters tall, has the same shape, and is solid and made of "
        "the same material. (# meter = # centimeters; # metric ton = # kilograms)",
        "What is the mass of the statue, in metric tons?",
    )
    low, mass, high, one, per_m, ton, per_t = n
    factor = high * per_m / low / one
    grown = mass
    for _ in range(3):
        grown *= factor
    return grown / per_t * ton


def _s26(q):
    n = says(
        q,
        "Six identical machines fill # bottles in # minutes.",
        "At the same rate, how many minutes do # of these machines need to fill # bottles?",
    )
    machines, bottles, minutes, fewer, more = 6, n[0], n[1], n[2], n[3]
    each = bottles / (machines * minutes)
    return equals(q, more / (each * fewer))


def _s27(q):
    n = says(
        q,
        "Water runs into a trough from hose A. Ten minutes later hose B is opened as well. "
        "Both run at constant rates.",
        "Time (minutes) | Water in the trough (liters) / # | # / # | # / # | # / # | # / # | #",
        "How many minutes would hose B alone take to put # liters into the trough?",
    )
    rows = [n[i : i + 2] for i in range(0, 10, 2)]
    a = (rows[1][1] - rows[0][1]) / (rows[1][0] - rows[0][0])
    both = (rows[4][1] - rows[3][1]) / (rows[4][0] - rows[3][0])
    return n[10] / (both - a)


def _s28(q):
    n = says(
        q,
        "A stable has enough hay to feed # horses for # days. After # days, # more horses "
        "arrive. Every horse eats the same amount each day.",
        "For how many more days will the hay that is left feed all the horses?",
    )
    horses, days, gone, extra = n
    hay = horses * days
    for _ in range(int(gone)):
        hay -= horses
    return equals(q, hay / (horses + extra))


def _s29(q):
    n = says(
        q,
        "On a bicycle, each full turn of the pedals turns the rear wheel # times. The rear "
        "wheel travels # meters in each of its turns. (# kilometer = # meters)",
        "A rider turns the pedals # times each minute. What is the speed of the bicycle, "
        "in kilometers per hour?",
    )
    gear, roll, one, km, rate = n
    metres = sum(roll for _ in range(int(gear * rate)))
    return equals(q, metres * 60 / (km * one))


def _s30(q):
    n = says(
        q,
        "A batch of # crayons takes # cups of wax pellets, and # cup of these pellets "
        "weighs # ounces. A crayon maker has a #-pound bag of the pellets. (# pound = # "
        "ounces)",
        "What is the greatest number of boxes of # crayons each that the maker can fill "
        "from the bag?",
    )
    batch, cups, one_cup, weight, bag, one, per_pound, box = n
    flour = bag * per_pound / one
    need = cups * weight * box / batch / one_cup
    boxes = 0
    while (boxes + 1) * need <= flour:
        boxes += 1
    return equals(q, boxes)


def _s31(q):
    n = says(
        q,
        "A watch loses # seconds every # hours.",
        "After how many days will it be # minutes behind?",
    )
    lost, every, behind = n
    hours = walk(lambda h: h * float(lost / every) - float(behind * 60), 0, 100_000)
    return exact(hours / 24)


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
