"""Machine checks of the hand-written questions on margin of error.

The skill has no template, and a module without one must start with ``_`` so that the build does
not look for templates in it. Each check reads the printed sentences, question included, and works
the number out from them: it tries every candidate value where a check can, and does not repeat
the sum in the explanation.
"""

from __future__ import annotations

import re
from fractions import Fraction

from apcy.trainer.template import plain_text


def _read(q, *patterns: str) -> list[str]:
    """The groups of the story and then of the question line, both of which must be recognized."""
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    found = []
    for pattern, text in zip(patterns, (story, question), strict=True):
        match = re.fullmatch(pattern, text)
        if not match:
            raise ValueError(f"another question than the one this check answers: {text!r}")
        found += [group.replace(",", "") for group in match.groups()]
    return found


def _percent_options(q) -> dict[str, Fraction]:
    return {
        ident: Fraction(plain_text(content).rstrip("%")) for ident, content in q.options.items()
    }


def _plausible(q) -> str:
    """s01: the one option within the margin of the estimate."""
    estimate, margin = map(
        Fraction,
        _read(
            q,
            r"A random sample of households in a town gave an estimate that (\d+)% of all "
            r"households there own a bicycle\. The margin of error is (\d+) percentage points\.",
            r"Which is a plausible value for the percent of all households in the town that own "
            r"a bicycle\?",
        ),
    )
    (found,) = [k for k, v in _percent_options(q).items() if abs(v - estimate) <= margin]
    return found


def _scaled(q) -> Fraction:
    """s02: the whole count whose share of all members equals the share of the sample."""
    members, sample, yes = map(
        int,
        _read(
            q,
            r"A library has ([\d,]+) members\. In a random sample of (\d+) of them, (\d+) said "
            r"they had used a study room this year\.",
            r"Based on the sample, what is the best estimate of the number of all members who had "
            r"used a study room this year\?",
        ),
    )
    (found,) = [n for n in range(members + 1) if n * sample == yes * members]
    return Fraction(found)


def _fewest(q) -> Fraction:
    """s05: the smallest count of residents whose share is still within the margin."""
    residents, estimate, margin = map(
        int,
        _read(
            q,
            r"A county has ([\d,]+) residents\. A poll of a random sample of them estimates that "
            r"(\d+)% favor a new bus route, with a margin of error of (\d+) percentage points\.",
            r"What is the smallest plausible number of county residents who favor the route\?",
        ),
    )
    return Fraction(
        next(
            n
            for n in range(residents + 1)
            if abs(100 * n - estimate * residents) <= margin * residents
        )
    )


def _margin(q) -> Fraction:
    """s06: the margin, in tenths, that reaches both ends from one middle value."""
    low, high = map(
        Fraction,
        _read(
            q,
            r"A company sampled some of its workers at random\. From the sample mean and its "
            r"margin of error, it reported that the mean commute of all its workers is plausibly "
            r"between ([\d.]+) and ([\d.]+) minutes\.",
            r"What was the margin of error, in minutes\?",
        ),
    )
    (found,) = [
        Fraction(m, 10)
        for m in range(1, 500)
        for middle in [low + Fraction(m, 10)]
        if middle + Fraction(m, 10) == high
    ]
    return found


def _largest_margin(q) -> str:
    """s07: a margin for each row from the usual estimate, and the day of the largest."""
    _read(
        q,
        r"On four days, a different random sample of students at one school was asked the same "
        r"question about lunch\.",
        r"The estimate from which day most likely has the largest margin of error\?",
    )
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    spread = {}
    for day, asked, percent in rows:
        p = Fraction(percent.rstrip("%")) / 100
        spread[day] = p * (1 - p) / int(asked)  # the square of the standard error
    widest = max(spread, key=spread.get)
    (found,) = [ident for ident, content in q.options.items() if plain_text(content) == widest]
    return found


def _percent_margin(q) -> Fraction:
    """s11: the number of points that reaches both ends of the range from its middle."""
    residents, low, high = map(
        int,
        _read(
            q,
            r"A town has ([\d,]+) residents\. From a random sample, a researcher reports that the "
            r"number of residents who own a dog is plausibly between ([\d,]+) and ([\d,]+)\. The "
            r"two ends are one margin of error below and above the estimate\.",
            r"What is the margin of error of the estimated percent of dog owners, in percentage "
            r"points\?",
        ),
    )
    shares = [Fraction(100 * n, residents) for n in (low, high)]
    (found,) = [m for m in range(1, 50) if shares[0] + m == shares[1] - m]
    return Fraction(found)


def _least_total(q) -> Fraction:
    """s12: the bags added up one at a time at the lightest plausible mean."""
    bags, mean, margin, per = map(
        int,
        _read(
            q,
            r"A shipment holds ([\d,]+) bags of rice\. In a random sample of the bags, the mean "
            r"mass was (\d+) grams\. The margin of error for the mean mass of all the bags is "
            r"(\d+) grams\.",
            r"What is the smallest plausible total mass of all the bags, in kilograms\? "
            r"\(1 kilogram = ([\d,]+) grams\)",
        ),
    )
    return Fraction(sum(mean - margin for _ in range(bags)), per)


CHECKS = {
    "s01": _plausible,
    "s02": _scaled,
    "s05": _fewest,
    "s06": _margin,
    "s07": _largest_margin,
    "s11": _percent_margin,
    "s12": _least_total,
}
