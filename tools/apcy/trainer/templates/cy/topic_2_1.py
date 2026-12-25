"""Topic 2.1: rating and ranking risks from a printed table.

Easy reads one line of a printed rating rule, or works out one risk's expected yearly loss.
Medium compares that loss across four risks, or ranks three rated risks. Hard sets what a fix
saves against its price, or looks for the change that moves a rating. solvers/topic_2_1.py reads
the printed rule and tables back and judges every option.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations
from random import Random

from apcy.trainer import distract
from apcy.trainer.template import (
    Choices,
    Draft,
    Numeric,
    Option,
    Reject,
    Template,
    bullets,
    paragraph,
    table,
)
from apcy.trainer.templates.cy.solvers import topic_2_1 as solvers

SKILL = "cy-2-1"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# Unit 2's organizations in registry/scenarios.yaml.
PLACES = (
    "Ironquay Foundry",
    "Wrenfield Daycare",
    "Osierbank Stables",
    "Marlpit Brewery",
    "Cobblestep Theatre",
    "Fennholt Laboratory",
    "Gullwing Marina",
    "Peatmoor Library",
)
LIKELIHOOD = ("Unlikely", "Possible", "Likely")
IMPACT = ("Minor", "Substantial", "Severe")
RATING = ("Low", "Moderate", "High")
# Rating rules: a row for each likelihood, a column for each impact. The framework sets no
# universal grid, so each organization prints its own. Both factors count in every rule, and none
# rates a minor harm High. A rule that leans one way has its mirror image, so that neither factor
# alone is the better guess.
_LEANING = (
    ((0, 0, 0), (0, 0, 1), (1, 1, 2)),  # slow to rate high
    ((0, 0, 0), (0, 1, 1), (1, 2, 2)),  # nothing unlikely above low
    ((0, 0, 1), (0, 1, 1), (1, 2, 2)),  # high only when likely
    ((0, 0, 1), (1, 1, 1), (1, 2, 2)),  # possible is never low
    ((0, 0, 1), (1, 1, 2), (1, 2, 2)),  # low only when unlikely
)
GRIDS = (
    ((0, 0, 1), (0, 1, 2), (1, 2, 2)),  # the unit guide's
    *_LEANING,
    *(tuple(zip(*grid)) for grid in _LEANING),
)
CELLS = tuple((likely, harm) for likely in range(3) for harm in range(3))

# name: how often it happens in a year, and what one time costs.
ONCE = {5: Fraction(1, 5), 4: Fraction(1, 4), 2: Fraction(1, 2)}
RISKS = {
    "Laptop theft": ((ONCE[2], 1, 2, 3), (800, 1000, 1200, 2000)),
    "Phishing email": ((2, 3, 4, 6, 12), (200, 400, 600, 1000)),
    "Cellar flood": ((ONCE[5], ONCE[4], ONCE[2]), (4000, 6000, 8000, 12000)),
    "Power cut": ((1, 2, 3, 4, 6), (200, 400, 600, 1000)),
    "Card cloning": ((ONCE[4], ONCE[2], 1, 2), (600, 1000, 2000, 4000)),
    "Kiosk damage": ((2, 3, 4, 6, 12), (100, 200, 400, 600)),
    "Cable cutting": ((ONCE[5], ONCE[2], 1, 2), (1000, 2000, 4000, 6000)),
    "Server theft": ((ONCE[5], ONCE[4]), (8000, 12000, 20000)),
    "Tailgating": ((3, 4, 6, 12), (200, 400, 800)),
}
# Those that happen several times a year often enough for a fix to pay.
FIXABLE = ("Laptop theft", "Phishing email", "Power cut", "Kiosk damage", "Tailgating")
# What a fix leaves of the yearly loss.
EFFECTS = {
    "half as often": Fraction(1, 2),
    "half the cost": Fraction(1, 2),
    "stops it": Fraction(0),
}


def _rule(grid) -> list[dict]:
    lines = [
        f"{LIKELIHOOD[row]}: minor {RATING[a]}, substantial {RATING[b]}, severe {RATING[c]}"
        for row, (a, b, c) in enumerate(grid)
    ]
    return [bullets(lines)]


def _rated(place: str, grid, rows: list[tuple[str, tuple[int, int]]]) -> list[dict]:
    return [
        paragraph(f"{place} rates its risks with this rule, by likelihood and then impact."),
        *_rule(grid),
        table(
            ("Risk", "Likelihood", "Impact"),
            [(name, LIKELIHOOD[likely], IMPACT[harm]) for name, (likely, harm) in rows],
        ),
    ]


def _cell(cell: tuple[int, int]) -> str:
    return f"{LIKELIHOOD[cell[0]].lower()} and {IMPACT[cell[1]].lower()}"


def _money(value) -> str:
    return f"${int(value):,}"


def _often(rate) -> str:
    return f"{int(rate)} a year" if rate >= 1 else f"1 in {int(1 / rate)} years"


def _choice(right: tuple[str, str], wrong: list[tuple[str, str, str | None]]) -> Choices:
    """Four options from (words, feedback) for the key and (words, feedback, trap) for the rest."""
    options = [Option(right[0], right[1], True)]
    options += [Option(words, why, False, trap) for words, why, trap in wrong]
    return Choices(tuple(options))


# -- easy: one line of the rule ----------------------------------------------------


def _rivals(wanted: int) -> dict[tuple, list]:
    """Each (grid, key) whose rating adding up the two levels does not settle: another row,
    rated otherwise, adds to as much or more (toward High), or as little or less (toward Low)."""
    sign = 1 if wanted else -1
    found = {}
    for number, grid in enumerate(GRIDS):
        for key in CELLS:
            if grid[key[0]][key[1]] != wanted:
                continue
            rivals = [
                c for c in CELLS if grid[c[0]][c[1]] != wanted and sign * (sum(c) - sum(key)) >= 0
            ]
            if rivals:
                found[number, key] = rivals
    return found


RIVALS = {wanted: _rivals(wanted) for wanted in (0, 2)}


def _one_rating(rng: Random, wanted: int) -> Draft:
    """Which of four risks the rule rates High, or Low."""
    number, key = rng.choice(sorted(RIVALS[wanted]))
    grid = GRIDS[number]
    outside = [c for c in CELLS if grid[c[0]][c[1]] != wanted]
    sign = 1 if wanted else -1  # toward High, or toward Low
    rivals = RIVALS[wanted][number, key]
    beyond = [c for c in rivals if sign * (sum(c) - sum(key)) > 0]
    rival = rng.choice(beyond or rivals)

    def pull(cell) -> int:
        """How far a cell looks more like the answer than the key does, on one factor."""
        return max(sign * (cell[0] - key[0]), sign * (cell[1] - key[1]))

    # Another wrong row beats the key on one factor where the rule has such a row.
    tempting = [c for c in outside if pull(c) > 0 and c != rival]
    others = [rival, *rng.sample(tempting, min(1, len(tempting)))]
    others += rng.sample([c for c in outside if c not in others], 3 - len(others))
    names = rng.sample(sorted(RISKS), 4)
    rows = list(zip(names, [key, *others]))
    rng.shuffle(rows)
    name_of = {cell: name for name, cell in rows}
    word = RATING[wanted]
    end = "top" if wanted else "bottom"

    def why(cell) -> tuple[str, str | None]:
        said = f"It is {_cell(cell)}, which the rule rates {RATING[grid[cell[0]][cell[1]]]}."
        likelier = sign * (cell[0] - key[0]) > 0
        heavier = sign * (cell[1] - key[1]) > 0
        if heavier:
            return f"{said} Its impact is nearer the {end}, but likelihood counts too.", (
                "one-factor"
            )
        if likelier:
            return f"{said} Its likelihood is nearer the {end}, but impact counts too.", (
                "one-factor"
            )
        if grid[cell[1]][cell[0]] == wanted:
            swapped = f"It would be {word} with its two words swapped"
            return f"{said} {swapped}: likelihood picks the line.", None
        if grid[cell[0]][cell[1]] == 2 - wanted:
            return f"{said} That is the far end of the scale from {word}.", None
        return f"{said} Moderate is the middle rating, not {word}.", None

    return Draft(
        stem=[
            *_rated(rng.choice(PLACES), grid, rows),
            paragraph(f"Which risk does this rule rate {word}?"),
        ],
        answer=_choice(
            (name_of[key], f"It is {_cell(key)}, and the rule rates that {word}."),
            [(name_of[c], *why(c)) for c in others],
        ),
        explanation=(
            f"Take each risk's likelihood line, then its impact. {name_of[key]} is {_cell(key)}, "
            f"the one risk here rated {word}."
        ),
        identity=f"{word} {number} {sorted([key, *others])} {key}",
    )


# -- medium: expected yearly loss --------------------------------------------------


PART = {2: "half", 4: "a quarter", 5: "a fifth"}
ONE_LOSS_QUESTION = "What is the expected yearly loss from this risk, in dollars?"


# (risk, how often, cost) for one risk. Where it happens several times a year, the cost divides by
# that number, so that the slip of dividing prints; once a year would leave nothing to work out.
_ONES = [
    (name, Fraction(rate), cost)
    for name, (rates, costs) in RISKS.items()
    for rate in rates
    for cost in costs
]
ONE_RARE = [one for one in _ONES if one[1] < 1]
ONE_OFTEN = [one for one in _ONES if one[1] > 1 and one[2] % one[1] == 0]


def _one_loss(rng: Random) -> Draft:
    """How often times cost for one risk, typed: the step that comparing four risks builds on."""
    # Drawn first: whether it happens less than once a year.
    rare = rng.random() < 0.6
    name, rate, cost = rng.choice(ONE_RARE if rare else ONE_OFTEN)
    key = int(rate * cost)
    if rare:
        years = int(1 / rate)
        part = f"1 in {years} years is {PART[years]} of a time a year"
        slips = [
            (str(cost * years), f"{part}, not {years} times.", None),
            (str(cost), f"That is what one time costs. {part}.", "one-factor"),
        ]
        worked = f"{part}, so take {PART[years]} of {_money(cost)}: {_money(key)} a year."
    else:
        slips = [
            (
                str(cost),
                f"That is what one time costs. It happens {int(rate)} times a year.",
                "one-factor",
            ),
            (str(int(cost / rate)), "This divides by how often. Multiply by it.", None),
        ]
        worked = f"{int(rate)} times a year at {_money(cost)} each is {_money(key)} a year."
    return Draft(
        stem=[
            paragraph(f"{rng.choice(PLACES)} estimates one risk."),
            table(("Risk", "How often", "Cost each time"), [(name, _often(rate), _money(cost))]),
            paragraph(ONE_LOSS_QUESTION),
        ],
        answer=Numeric(key, distract.near(str(key), slips)),
        explanation=f"Expected yearly loss is how often a year times the cost each time. {worked}",
        identity=f"one loss {rate} {cost}",
    )


def _draw_risk(rng: Random, name: str) -> tuple[Fraction, int]:
    rates, costs = RISKS[name]
    return Fraction(rng.choice(rates)), rng.choice(costs)


def _largest_loss(rng: Random) -> Draft:
    # Drawn first: whether the key is the dearest each time, the most frequent, or neither.
    case = rng.choice(("dearest", "frequent", "neither"))
    for _ in range(2000):
        names = rng.sample(sorted(RISKS), 4)
        drawn = {name: _draw_risk(rng, name) for name in names}
        loss = {name: rate * cost for name, (rate, cost) in drawn.items()}
        first, second = sorted(loss.values(), reverse=True)[:2]
        if first * 9 < second * 10:  # too close to tell apart at a glance
            continue
        key = max(loss, key=loss.get)
        rates = sorted((rate for rate, _ in drawn.values()), reverse=True)
        costs = sorted((cost for _, cost in drawn.values()), reverse=True)
        dearest = drawn[key][1] == costs[0]
        frequent = drawn[key][0] == rates[0]
        if rates[0] == rates[1] or costs[0] == costs[1]:
            continue
        if (dearest, frequent) == (case == "dearest", case == "frequent"):
            break
    else:
        raise Reject("no table of losses suits this case")
    # What a reader gets who takes "1 in 4 years" for 4 a year.
    misread = {
        name: (rate if rate >= 1 else 1 / rate) * cost for name, (rate, cost) in drawn.items()
    }
    fooled = max(misread, key=misread.get)

    def why(name: str) -> tuple[str, str | None]:
        rate, cost = drawn[name]
        said = (
            f"{_often(rate)} at {_money(cost)} each comes to {_money(loss[name])} a year, less "
            f"than {_money(loss[key])}."
        )
        if name == fooled and rate < 1:
            years = int(1 / rate)
            return (
                f"{said} 1 in {years} years is {PART[years]} of a time a year, not {years} times.",
                None,
            )
        if cost == max(c for _, c in drawn.values()):
            return f"{said} It costs the most each time, but happens less.", "one-factor"
        if rate == max(r for r, _ in drawn.values()):
            return f"{said} It happens most often, but each time costs less.", "one-factor"
        return said, None

    rows = [(name, _often(drawn[name][0]), _money(drawn[name][1])) for name in names]
    worked = f"{_money(loss[key])} a year"
    return Draft(
        stem=[
            paragraph(f"{rng.choice(PLACES)} estimates four risks."),
            table(("Risk", "How often", "Cost each time"), rows),
            paragraph("Which risk has the largest expected yearly loss?"),
        ],
        answer=_choice(
            (key, f"How often times cost gives {worked}, the most of the four."),
            [(name, *why(name)) for name in names if name != key],
        ),
        explanation=(
            "Expected yearly loss is how often a year times the cost each time: "
            + "; ".join(f"{name.lower()} {_money(loss[name])}" for name in names)
            + "."
        ),
        identity=f"loss {sorted((str(r), c) for r, c in drawn.values())}",
    )


# -- medium: ranking by rating -----------------------------------------------------


def _agreement(option: tuple, options: list[tuple]) -> int:
    """How many of the pairs "this one before that one" an ordering shares with the others."""

    def pairs(order):
        return {(a, b) for i, a in enumerate(order) for b in order[i + 1 :]}

    return sum(len(pairs(option) & pairs(other)) for other in options if other != option)


def _orderings() -> list[list[tuple]]:
    """Every (grid, three cells, wrong orderings), grouped by where the key stands among the four
    options by how much they share with each other: a guesser must not gain from that."""
    by_place: list[list[tuple]] = [[], [], [], []]
    for number, grid in enumerate(GRIDS):
        for cells in permutations(CELLS, 3):
            ratings = [grid[a][b] for a, b in cells]
            if ratings != [2, 1, 0]:  # listed from the highest rating: the key
                continue
            key = (0, 1, 2)
            slips = {}
            slips[key[::-1]] = "reverse"
            for factor, label in ((0, "likelihood"), (1, "impact")):
                values = [cell[factor] for cell in cells]
                if len(set(values)) == 3:
                    order = tuple(sorted(key, key=lambda i: -values[i]))
                    slips.setdefault(order, label)
                    slips.setdefault(order[::-1], f"reverse {label}")
            slips.pop(key, None)
            found = list(slips.items())
            for i in range(len(found)):
                for j in range(i + 1, len(found)):
                    for k in range(j + 1, len(found)):
                        wrong = (found[i], found[j], found[k])
                        options = [key, *(order for order, _ in wrong)]
                        scores = [_agreement(option, options) for option in options]
                        above = sum(score > scores[0] for score in scores[1:])
                        ties = sum(score == scores[0] for score in scores[1:])
                        for place in range(above, above + ties + 1):
                            by_place[place].append((number, cells, wrong))
    return by_place


ORDERINGS = _orderings()
SLIPPED = {
    "reverse": "This runs from the lowest rating to the highest.",
    "likelihood": "This ranks by likelihood alone.",
    "impact": "This ranks by impact alone.",
}


def _ranking(rng: Random) -> Draft:
    place = rng.choice([p for p in range(4) if ORDERINGS[p]])
    number, cells, wrong = rng.choice(ORDERINGS[place])
    grid = GRIDS[number]
    names = rng.sample(sorted(RISKS), 3)
    rows = list(zip(names, cells))
    rng.shuffle(rows)

    def listed(order) -> str:
        first, *rest = (names[i] for i in order)
        return ", ".join([first, *(name.lower() for name in rest)])

    rated = ", ".join(f"{name.lower()} {RATING[2 - i]}" for i, name in enumerate(names))

    def misplaced(order, slip: str) -> str:
        if slip in SLIPPED:
            return SLIPPED[slip]
        early, late = next((a, b) for a, b in zip(order, order[1:]) if a > b)
        low, high = (f"{names[i].lower()} ({RATING[2 - i]})" for i in (early, late))
        return f"This puts {low} ahead of {high}."

    return Draft(
        stem=[
            *_rated(rng.choice(PLACES), grid, rows),
            paragraph("Which list runs from the highest rating to the lowest?"),
        ],
        answer=_choice(
            (listed((0, 1, 2)), f"The rule gives {rated}."),
            [
                (
                    listed(order),
                    f"{misplaced(order, slip)} The rule gives {rated}.",
                    "one-factor" if slip in ("likelihood", "impact") else None,
                )
                for order, slip in wrong
            ],
        ),
        explanation=f"Rate each risk first, then sort by rating: {rated}.",
        identity=f"order {number} {cells} {[c for _, c in rows]}",
    )


# -- hard: what a fix is worth -----------------------------------------------------


NO_FIX = "No fix here pays for itself"


def _fix_name(risk: str) -> str:
    return f"The {risk.lower()} fix"


def _best_fix(rng: Random) -> Draft:
    # Drawn first: which of the three fixes is the answer, or none of them.
    # Where one is, also its place among the prices and among the yearly losses: were it as a rule
    # the middle one, no sum would be needed.
    winner = rng.choice((0, 1, 2, None))
    for attempt in range(6000):
        if attempt % 600 == 0:  # some pairs of places cannot be had: draw others
            by_price, by_loss = rng.randrange(3), rng.randrange(3)
        names = rng.sample(FIXABLE, 3)
        drawn = {name: _draw_risk(rng, name) for name in names}
        effect = {name: rng.choice(sorted(EFFECTS)) for name in names}
        loss = {name: rate * cost for name, (rate, cost) in drawn.items()}
        removed = {name: loss[name] * (1 - EFFECTS[effect[name]]) for name in names}
        # A price above what one time costs: judged against one incident, no fix would pay.
        price = {
            name: drawn[name][1] + rng.choice((100, 200, 400, 600, 800, 1200, 2000, 3000))
            for name in names
        }
        net = {name: removed[name] - price[name] for name in names}
        key = None if winner is None else names[winner]
        if key is None:
            if any(value > -100 for value in net.values()):
                continue
        else:
            rest = [value for name, value in net.items() if name != key]
            if net[key] < 200 or net[key] - max(rest) < 200:
                continue
        tops = {
            "removes": max(names, key=removed.get),
            "loses": max(names, key=loss.get),
            "cheap": min(names, key=price.get),
        }
        if (
            len(set(removed.values())) < 3
            or len(set(loss.values())) < 3
            or len(set(price.values())) < 3
        ):
            continue
        if key is None:
            break
        # The one fix that stops its risk is no better a guess than the others.
        whole = [name for name in names if effect[name] == "stops it"]
        if whole == [key] and rng.random() < 0.5:
            continue
        # Nor is the one that removes the most, before its price is taken off.
        if tops["removes"] == key and rng.random() < 0.6:
            continue
        # Nor is the one for what happens most often.
        if drawn[key][0] == max(rate for rate, _ in drawn.values()) and rng.random() < 0.4:
            continue
        if (
            sorted(names, key=price.get).index(key) == by_price
            and sorted(names, key=loss.get).index(key) == by_loss
        ):
            break
    else:
        raise Reject("no three fixes suit this answer")

    def sums(name: str) -> str:
        gain = net[name]
        if not gain:
            return f"It removes {_money(removed[name])} a year and costs just as much."
        end = f"{_money(gain)} ahead" if gain > 0 else f"{_money(-gain)} behind"
        return (
            f"It removes {_money(removed[name])} a year for {_money(price[name])}, "
            f"which leaves the business {end}."
        )

    def why(name: str) -> tuple[str, str | None]:
        if name == tops["removes"]:
            return f"{sums(name)} It removes the most, but the price comes off that.", (
                "one-factor"
            )
        if name == tops["loses"]:
            return f"{sums(name)} The biggest risk does not make its fix the one that pays most.", (
                "one-factor"
            )
        if name == tops["cheap"]:
            said = f"{sums(name)} The lowest price says nothing about what it removes."
            return said, "one-factor"
        return sums(name), None

    if key is None:
        right = (NO_FIX, "Each fix costs more in a year than the loss it removes.")
        wrong = [(_fix_name(name), *why(name)) for name in names]
    else:
        right = (_fix_name(key), f"{sums(key)} No other fix does as well.")
        others = [(_fix_name(name), *why(name)) for name in names if name != key]
        missed = (
            f"The {key.lower()} fix costs more than one incident, but it works all year: "
            f"it removes {_money(removed[key])} for {_money(price[key])}.",
        )
        wrong = [*others, (NO_FIX, missed[0], None)]
    return Draft(
        stem=[
            paragraph(f"{rng.choice(PLACES)} can buy one fix."),
            table(
                ("Risk", "How often", "Cost each time"),
                [(name, _often(drawn[name][0]), _money(drawn[name][1])) for name in names],
            ),
            table(
                ("Fix for", "Price a year", "Effect on risk"),
                [(name, _money(price[name]), effect[name]) for name in names],
            ),
            paragraph("Which fix, if any, leaves the business furthest ahead over a year?"),
        ],
        answer=_choice(right, wrong),
        explanation=(
            "For each fix take the yearly loss it removes, less its price: "
            + "; ".join(
                f"{name.lower()} {_money(removed[name])} less {_money(price[name])}"
                for name in names
            )
            + "."
        ),
        identity=f"fix {sorted((str(drawn[n]), effect[n], price[n]) for n in names)}",
    )


# -- hard: the change that moves a rating ------------------------------------------


NO_CHANGE = "No change here lowers a rating"
STEP = ("one step less likely", "one step less severe")


def _lowered(cell: tuple[int, int], factor: int) -> tuple[int, int]:
    return (cell[0] - (factor == 0), cell[1] - (factor == 1))


def _moves(grid) -> tuple[list, list]:
    """(cell, factor) pairs that lower the rating, and those that leave it."""
    lower, keep = [], []
    for cell in CELLS:
        for factor in (0, 1):
            if not cell[factor]:
                continue
            after = _lowered(cell, factor)
            bucket = lower if grid[after[0]][after[1]] < grid[cell[0]][cell[1]] else keep
            bucket.append((cell, factor))
    return lower, keep


def _which_change(rng: Random) -> Draft:
    # Drawn first: the factor the answer changes, or that no change works.
    factor = rng.choice((0, 0, 0, 1, 1, 1, None, None))
    grid = rng.choice(GRIDS)
    lower, keep = _moves(grid)
    count = 3 if factor is None else 2
    for _ in range(200):
        flat = rng.sample(keep, count)
        right = [] if factor is None else [rng.choice([m for m in lower if m[1] == factor])]
        moves = right + flat
        if len({cell for cell, _ in moves}) != 3 or {f for _, f in moves} != {0, 1}:
            continue
        # A risk rated Low already cannot be lowered: one such row beside a change that works, or
        # the rule need not be read.
        if sum(grid[a][b] == 0 for (a, b), _ in flat) <= (2 if factor is None else 1):
            break
    else:
        raise Reject("no three changes fit this rule")
    names = rng.sample(sorted(RISKS), 3)
    rows = list(zip(names, [cell for cell, _ in moves]))
    shown = rng.sample(rows, 3)

    def words(index: int) -> str:
        return f"{names[index]}: {STEP[moves[index][1]]}"

    def told(index: int) -> str:
        cell, which = moves[index]
        after = _lowered(cell, which)
        before, now = RATING[grid[cell[0]][cell[1]]], RATING[grid[after[0]][after[1]]]
        if before == now:
            return (
                f"{names[index]} is rated {before} when {_cell(cell)}, and still {now} when "
                f"{_cell(after)}."
            )
        return (
            f"{names[index]} goes from {_cell(cell)}, rated {before}, to {_cell(after)}, "
            f"rated {now}."
        )

    flat_note = "A step down in one factor does not always reach a lower rating."
    if factor is None:
        right_option = (NO_CHANGE, "Each of the three new lines gives the rating it had.")
        wrong = [(words(i), f"{told(i)} {flat_note}", None) for i in range(3)]
        explanation = " ".join(told(i) for i in range(3))
    else:
        right_option = (words(0), told(0))
        wrong = [(words(i), f"{told(i)} {flat_note}", None) for i in (1, 2)]
        wrong.append((NO_CHANGE, f"One of them does. {told(0)}", None))
        explanation = f"Read the rule at the old place and at the new one. {told(0)}"
    return Draft(
        stem=[
            *_rated(rng.choice(PLACES), grid, shown),
            paragraph("Which change, if any, lowers the rating of the risk it names?"),
        ],
        answer=_choice(right_option, wrong),
        explanation=explanation,
        identity=f"change {GRIDS.index(grid)} {moves} {[c for _, c in shown]}",
    )


def risk(rng: Random, level: str) -> Draft:
    # The form is drawn first, so that each takes about half of its level.
    second = rng.random() < 0.5
    if level == "easy":
        return _one_rating(rng, rng.choice((0, 2))) if second else _one_loss(rng)
    if level == "medium":
        return (_ranking if second else _largest_loss)(rng)
    return (_which_change if second else _best_fix)(rng)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        risk,
        solvers.risk,
        est_seconds={"easy": 40, "medium": 65, "hard": 105},
        lo=("2.1.D", "2.1.E"),
        code="1.C",
        author=AUTHOR,
    )
]
