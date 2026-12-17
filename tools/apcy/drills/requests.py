"""Match one reviewed web request to an attack class (EK 5.6.E.1 to 5.6.E.4).

Requests are printed in an inert review notation that the unit 5 guide also uses: the review tool
splits each submitted value into tokens and prints only those tokens, stops a path after its
parent-directory steps with `[omitted]`, and reports the whole request's size. No line holds a
working input; each holds only the indicator a reviewer recognizes.

No A0.5 helper classifies requests, so `indicators` below does it from the printed line, with one
rule per framework statement. A line with the indicators of two classes, or a size between normal
and oversized, is degenerate and redrawn.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

from apcy.drills.core import Degenerate, Problem, arrange, fence, read_fence
from apcy.drills.pool import DEFAULT, Pool

COVERAGE = ("LO-5.6.E", "EK-5.6.E.1", "EK-5.6.E.2", "EK-5.6.E.3", "EK-5.6.E.4")
SQL = "SQL injection"
XSS = "Cross-site scripting (XSS)"
TRAVERSAL = "Directory traversal"
OVERFLOW = "Buffer overflow attempt"
NONE = "No attack indicator"
CLASSES = (SQL, XSS, TRAVERSAL, OVERFLOW, NONE)
NORMAL_LIMIT = 2000  # bytes: an ordinary request here stays below this
OVERSIZED = 8000  # bytes: at or above this a request is oversized
SQL_DELIMITERS = ("'", '"')
SQL_MARKERS = ("OR", "1=1", "--", "WHERE", "FROM", "IN")
WORDS = (
    "harbor",
    "tides",
    "ferns",
    "chess",
    "poetry",
    "maps",
    "knitting",
    "comets",
    "orchards",
    "lanterns",
    "rivers",
    "bridges",
    "puzzles",
    "weaving",
    "birds",
    "recipes",
)
PATHS = ("/search", "/catalog", "/holds", "/renew", "/events", "/reviews", "/notes", "/covers")
FIELDS = ("title", "author", "subject", "note", "comment", "query")
_LINE = re.compile(
    r"(?P<clock>\d{2}:\d{2}:\d{2}) (?P<method>GET|POST) (?P<path>\S+) "
    r"field=(?P<field>\w+) value=\[(?P<value>[^\]]*)\] bytes=(?P<bytes>\d+)"
)


@dataclass(frozen=True)
class RequestSpec:
    clock: str
    method: str
    path: str
    field: str
    tokens: tuple[str, ...]
    size: int

    def line(self) -> str:
        return (
            f"{self.clock} {self.method} {self.path} field={self.field} "
            f"value=[{', '.join(self.tokens)}] bytes={self.size}"
        )


def indicators(line: str) -> set[str]:
    """The attack classes whose indicator the printed line shows. Raises on a size in the gap
    between normal and oversized, which the framework gives no rule for."""
    found = _LINE.fullmatch(line)
    if not found:
        raise ValueError(f"not a review line: {line!r}")
    tokens = [token.strip() for token in found["value"].split(",") if token.strip()]
    size = int(found["bytes"])
    classes = set()
    if any(token in SQL_DELIMITERS for token in tokens) and any(
        token in SQL_MARKERS for token in tokens
    ):
        classes.add(SQL)
    if any(token.lower() == "<script>" for token in tokens):
        classes.add(XSS)
    if "../" in found["path"]:
        classes.add(TRAVERSAL)
    if size >= OVERSIZED:
        classes.add(OVERFLOW)
    elif size >= NORMAL_LIMIT:
        raise ValueError(f"size {size} is neither normal nor oversized")
    return classes


def classify(line: str) -> str | None:
    """The one class the line shows, `No attack indicator`, or None when it shows two."""
    found = indicators(line)
    if len(found) > 1:
        return None
    return next(iter(found)) if found else NONE


class RequestClass:
    name = "request-class"
    title = "Match a request to an attack class"
    coverage = COVERAGE
    intro = (
        "Each problem prints one request from the library site's review log. The review tool "
        "prints a submitted value only as the tokens it split it into, cuts a path off after any "
        "parent-directory steps with `[omitted]`, and gives the size of the whole request in "
        f"bytes. Requests here normally stay under {NORMAL_LIMIT:,} bytes; {OVERSIZED:,} or more "
        "is oversized. Choose the attack class the indicator points to, or say there is none."
    )

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> RequestSpec:
        target = rng.choice(CLASSES)
        clock = f"{rng.randint(8, 21):02d}:{rng.randrange(60):02d}:{rng.randrange(60):02d}"
        method = rng.choice(("GET", "POST"))
        path = rng.choice(PATHS)
        words = rng.sample(WORDS, rng.randint(1, 3))
        tokens: list[str] = list(words)
        size = rng.randint(180, NORMAL_LIMIT - 1)
        if target == SQL:
            tokens = [
                *rng.sample(words, rng.randint(0, 1)),
                rng.choice(SQL_DELIMITERS),
                *rng.sample(SQL_MARKERS, rng.randint(1, 3)),
            ]
        elif target == XSS:
            tokens = [*rng.sample(words, rng.randint(0, len(words))), "<script>"]
            rng.shuffle(tokens)
        elif target == TRAVERSAL:
            method = "GET"
            path = f"{path}/" + "../" * rng.randint(1, 4) + "[omitted]"
        elif target == OVERFLOW:
            size = rng.randint(OVERSIZED, 24000)
        # Now and then add a second indicator; `check` must refuse it.
        if rng.random() < 0.08:
            size = rng.choice((rng.randint(NORMAL_LIMIT, OVERSIZED - 1), rng.randint(9000, 20000)))
        return RequestSpec(clock, method, path, rng.choice(FIELDS), tuple(tokens), size)

    def check(self, spec: RequestSpec) -> None:
        try:
            found = indicators(spec.line())
        except ValueError as error:
            raise Degenerate(str(error)) from error
        if len(found) > 1:
            raise Degenerate("the line shows indicators of more than one class")

    def pose(self, spec: RequestSpec, rng: random.Random) -> Problem:
        line = spec.line()
        correct = classify(line)
        assert correct is not None
        wrong = [name for name in CLASSES if name != correct]
        rng.shuffle(wrong)
        options, key = arrange(rng, correct, wrong, lambda text: text == correct)
        reasons = {
            SQL: "the value holds SQL delimiters and keywords or operators",
            XSS: "the value holds a `<script>` tag",
            TRAVERSAL: "the GET path climbs with parent-directory (`..`) steps",
            OVERFLOW: f"the request is {spec.size:,} bytes, far above the normal size",
            NONE: "the value holds ordinary words, the path has no parent step, the size is normal",
        }
        return Problem(
            self.name,
            "Which attack class does this request point to?",
            fence(line),
            options,
            key,
            correct,
            reasons[correct].capitalize() + ".",
        )

    def judge(self, problem: Problem) -> list[bool]:
        shown = classify(read_fence(problem.stimulus)[0])
        return [shown is not None and text == shown for text in problem.options]
