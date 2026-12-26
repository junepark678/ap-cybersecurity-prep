"""`apcy trainer check`: everything the gate refuses, listed in one run.

Each problem names the file, the line and the item. The checks are the schemas, the rules a schema
cannot express, the repository's safety, registry and style checks, the locks, the blind solves and
the near-duplicate comparison. The template engine proves every variant's key and shape; the rules
on what a learner reads run here over every variant too.
"""

from __future__ import annotations

import hashlib
import os
import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property
from importlib import import_module
from multiprocessing import get_context
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from apcy import blocks, content_lint, svg_safe
from apcy.content_text import (
    CODE,
    LOG,
    PROSE,
    ContentFile,
    Segment,
    all_strings,
    block_segments,
    scan_text,
)
from apcy.dupes import trainer as similar
from apcy.guard import APP_MARKS
from apcy.mathtex import check_math_text, check_tex
from apcy.schemas import format_path, validator
from apcy.trainer import distract, lock, review
from apcy.trainer.load import Bank, Item, Report, Skill, load, read_yaml, select
from apcy.versioned import MATH_DELIMITER, enterable_numeric_key
from apcy.yamlio import LoadError

ID_FORMS = {
    "authored": r"s\d{2,3}",
    "drill": r"d\d{2}",
    "template": r"t\d{1,2}[emh]-\d{3}",
}
# A letter or a position names an option, and the order of options changes. Each pattern reads one
# string: a feedback line or one block of an explanation.
_LETTER = r"\(?[A-D]\)?"
_LINK = r"(?i:\b(?:option|choice|answer|key)s?)(?:\s+(?i:is|are|was)\b|\s*:)\s*\(?"
_SENTENCE = r"(?:^|[.;!?]\s+)"
# "A" before a lowercase word is the article, and a letter before an operator is a variable.
_NAMED = (
    r"(?:[B-D]|A(?![ \t]+(?!(?:because|since|and|or|which|as)\b)[a-z]))"
    r"(?![\w'’-])(?![ \t]*[=<>+*/^_]|\()"
)
LETTER_REFERENCES = tuple(
    re.compile(pattern)
    for pattern in (
        # option B, choice (c)
        r"(?i:\b(?:option|choice|answer)s?)\s+\(?[A-D](?![\w'’-])",
        r"(?i:\b(?:option|choice)s?)\s+\(?[bcd](?![\w'’-])",
        # The answer is B. Answer: C. The key is (d).
        _LINK + _NAMED,
        _LINK + r"[bcd]\)?(?=\s*(?:[.,;!?]|$))",
        # B is the answer.
        r"(?<![\w'’(-])\(?[A-D]\)?\s+(?:is|was)\s+(?:the\s+)?(?:(?:correct|right|best)\s+)?"
        r"(?:answer|key|option|choice)\b(?=\s*(?:[.,;:!?)]|$|(?:because|since|here)\b))",
        # B is wrong.
        _SENTENCE + _LETTER + r"\s+(?:is|would be)\s+(?:in)?(?:correct|wrong|right)\b",
        # A and C both leave a splice.
        _SENTENCE + r"(?:(?i:both|neither|either)\s+)?" + _LETTER + r"(?:,\s*" + _LETTER + r")*,?"
        r"\s+(?:and|or|nor)\s+\(?[A-D](?![\w'’-])",
        # (b) drops the comma.
        r"(?:^|[.;:!?]\s+)\([A-Da-d]\)(?=\s)",
        # Unlike A, this keeps the verb.
        r"(?i:\b(?:unlike|like))\s+\(?[A-D]\)?(?=\s*(?:[,;.!?]|$|(?:and|or)\s+[A-D]\b))",
        # The second option runs the clauses together.
        r"(?i:\b(?:second|third|fourth)\s+(?:option|choice)s?\b|\b(?:first|last)\s+options?\b)",
        # The first choice keeps the verb. "Her first choice" and "the first choice of most" pass.
        r"(?i:(?<!['’]s )(?<!s['’] )(?<!\bmy )(?<!\byour )(?<!\bhis )(?<!\bher )(?<!\bits )"
        r"(?<!\bour )(?<!\btheir )(?<!\bwhose )\b(?:first|last)\s+choices?\b(?!\s+of\b))",
    )
)
# A capital standing alone: not a unit (°C), an abbreviation (D.C.) or part of a word (C-section).
_ALONE = r"(?<![\w°-])(?<![A-Za-z]['’.]){}(?![\w-]|['’](?!s\b)[A-Za-z]|\.[A-Za-z])"
# How a question uses a letter as a name. "A" at the start of a sentence is mostly the article.
LETTER_NAMES = re.compile(
    "|".join(
        (
            _ALONE.format("[BCDbcd]"),
            r"(?<=[A-Za-z0-9,] )" + _ALONE.format("A"),
            _ALONE.format("A") + r"(?=\s*(?:$|[,;:.?!)\]=<>+*/^_]|(?:and|or|is|has)\b))",
            r"(?<=\()a(?=\))",
        )
    )
)
_OPERATOR = r"[=<>+*/^×÷·±≤≥≠−#|∪∩]"
# B, C or D alone is an option unless the question uses it. A letter in a formula is not.
LONE_LETTER = re.compile(
    rf"(?<!{_OPERATOR})(?<!{_OPERATOR} )(?<! - )(?<!\w\()"
    + _ALONE.format("[BCD]")
    + rf"(?!\(| - |\s*{_OPERATOR})"
)
NOT_PROSE = ("tex", "id", "from", "to")  # formulas and diagram wiring inside blocks
TEX_SPAN = re.compile(r"\\\((.*?)\\\)|\\\[(.*?)\\\]", re.DOTALL)
# "(a) ... (b) ..." labels the parts of a sentence, not options.
LABELLED_LIST = re.compile(r"\(a\).*\(b\)", re.DOTALL)
ALL_OR_NONE = re.compile(
    r"\b(?:all|none|both|neither) of the above\b"
    r"|^(?:all|none) of (?:these|the others|the other (?:answers|choices|options))\.?$",
    re.IGNORECASE,
)
KEY_IDEA_WORDS = 120
EXAMPLES = ("worked", "more")  # the lists of worked examples on a sheet
PLAIN_LENGTH = 16
PLACES = Fraction(1, 1000)  # how near three decimal places come
FLOAT_SLACK = Fraction(1, 10**9)  # relative rounding error allowed to a machine check
# Per-skill limits on hand-written choice questions, read once a skill has enough of them.
STATS_MINIMUM = 20
# Hand-written questions for a Reading and Writing skill, and for Words in Context (ADR 0010, C37)
RW_TARGET = 120
RW_TARGETS = {"sat-rw-c-01": 150}
LEVEL_SHARE_PERCENT = 25  # of the target, for each level of a skill that has reached it
LONGEST_KEY_PERCENT = 35
# A " / " that is not between two digits.
RUN_IN = re.compile(r"(?<!\d) / | / (?!\d)")
# The repository's own limit for Cybersecurity keys, counted over a unit as for the drills.
CYBER_LONGEST_KEY_PERCENT = content_lint.KEY_LONGEST_LIMIT_PERCENT
NAME_WORD = r"[A-Z][a-zé]+(?:[-’'][A-Z]?[a-zé]+)?"
NAME_RUN = re.compile(rf"\b{NAME_WORD}(?:\s+(?:[A-Z]\.\s+)?{NAME_WORD})+")
OPENERS = frozenset(
    "A An The In On At By For From With When While After Before Because Although However Some Many "
    "Most Few Each Every This That These Those Its His Her Their Our But And Yet So If As Unlike "
    "Like During Since Until Professor Doctor Dr Today Here There Instead Similarly Researchers "
    "Scientists Historians Text".split()
)


def block_lists(data: dict[str, Any]) -> Iterator[tuple[str, Any]]:
    """Every list of blocks an item shows, with its field path."""
    for name in ("passage", "stem", "explanation"):
        if data.get(name) is not None:
            yield name, data[name]
    for index, option in enumerate(_options(data)):
        yield f"answer.options[{index}].content", option.get("content")


def _answer(data: dict[str, Any]) -> dict[str, Any]:
    answer = data.get("answer")
    return answer if isinstance(answer, dict) else {}


def _rows(value: Any) -> list[dict[str, Any]]:
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def _options(data: dict[str, Any]) -> list[dict[str, Any]]:
    return _rows(_answer(data).get("options"))


def plain_strings(data: dict[str, Any]) -> Iterator[tuple[str, str]]:
    """The strings an item shows outside blocks."""
    answer = _answer(data)
    for index, option in enumerate(_options(data)):
        yield f"answer.options[{index}].feedback", str(option.get("feedback", ""))
    for index, near in enumerate(_rows(answer.get("near"))):
        yield f"answer.near[{index}].feedback", str(near.get("feedback", ""))
    if answer.get("kind") == "short":
        yield "answer.format", str(answer.get("format", ""))


def _block_text(lists: Iterator[tuple[str, Any]], prefix: str) -> list[Segment]:
    found: list[Segment] = []
    for field, value in lists:
        found += block_segments(value, f"{prefix}{field}")
        for here, block in blocks.iter_blocks(value, f"{prefix}{field}"):
            if isinstance(block.get("long_description"), str):
                found.append(Segment(f"{here}.long_description", block["long_description"], PROSE))
    return found


def item_segments(data: dict[str, Any]) -> list[Segment]:
    prefix = f"items[{data.get('id')}]."
    found = _block_text(block_lists(data), prefix)
    found += [Segment(f"{prefix}{field}", text) for field, text in plain_strings(data) if text]
    return found


def _sheet_parts(sheet: dict[str, Any]) -> tuple[list[tuple[str, Any]], list[tuple[str, str]]]:
    lists = [("key_idea", sheet.get("key_idea"))]
    strings = [("title", str(sheet.get("title", "")))]
    for part in EXAMPLES:
        for index, example in enumerate(_rows(sheet.get(part))):
            here = f"{part}[{index}]"
            lists += [(f"{here}.{name}", example.get(name)) for name in ("prompt", "answer")]
            for number, step in enumerate(_rows(example.get("steps"))):
                lists.append((f"{here}.steps[{number}].do", step.get("do")))
                strings.append((f"{here}.steps[{number}].why", str(step.get("why", ""))))
    for index, trap in enumerate(_rows(sheet.get("traps"))):
        strings += [(f"traps[{index}].{k}", str(trap.get(k, ""))) for k in ("wrong", "right")]
    return [(field, value) for field, value in lists if value is not None], strings


def sheet_segments(sheet: dict[str, Any]) -> list[Segment]:
    lists, strings = _sheet_parts(sheet)
    found = _block_text(iter(lists), "sheet.")
    return found + [Segment(f"sheet.{field}", text) for field, text in strings if text]


def namespace(skill: Skill) -> str:
    return f"trainer-u{skill.id.split('-')[1]}" if skill.program == "cy" else "trainer"


def lint_content(root: Path, errors: list[str]) -> Iterator[tuple[ContentFile, list[Segment]]]:
    """Trainer text for `apcy lint safety` and `apcy registry check`."""
    if not (root / "trainer/skills.json").is_file():
        return
    bank, report = load(root)
    errors.extend(report.problems)
    for skill in bank.skills.values():
        # Drills are read where they live, under study/drills, by the same commands.
        for origin, name in (("authored", "items.yaml"), ("template", None)):
            segments = [s for i in skill.of(origin) for s in item_segments(i.data)]
            if segments:
                path = skill.directory / name if name else skill.directory
                yield ContentFile(namespace(skill), skill.directory, "trainer", path), segments
        if isinstance(skill.sheet, dict):
            path = skill.directory / "sheet.yaml"
            yield (
                ContentFile(namespace(skill), skill.directory, "trainer", path),
                sheet_segments(skill.sheet),
            )


@dataclass
class Rules:
    """The word lists and catalogues the checks read, loaded once."""

    root: Path

    def __post_init__(self) -> None:
        self.errors: list[str] = []
        # Strings already found clean, as (namespace, text, how it is read): the
        # variants of a template repeat most of theirs.
        self.clean: set[tuple] = set()
        self.registry = content_lint.load_registry(self.root, self.errors)
        self.lexicon = content_lint.load_lexicon(self.root, self.registry)
        self.denied = content_lint.load_denylist(self.root)
        self.trainer_denied = content_lint.load_denylist(self.root, content_lint.TRAINER)
        self.leaks = content_lint.leak_patterns(self.registry) if self.registry else []
        read = content_lint.read_words
        self.absolute = {w.casefold() for w in read(self.root, content_lint.ABSOLUTE_WORDS)}
        self.production = {w.casefold() for w in read(self.root, content_lint.PRODUCTION_WORDS)}

    @cached_property
    def objectives(self) -> dict[str, set[str]]:
        """Learning objectives by Cybersecurity skill id."""
        found = {}
        for path in sorted((self.root / "specs/framework").glob("unit-*.yaml")):
            for topic in read_yaml(path)["topics"]:
                found[f"cy-{topic['id'].replace('.', '-')}"] = {
                    row["id"] for row in topic["learning_objectives"]
                }
        return found

    @cached_property
    def codes(self) -> set[str]:
        skills = read_yaml(self.root / "specs/framework/skills.yaml")["skills"]
        return {row["id"] for row in skills if row["assessed"]}


def _best(error: Any) -> Iterator[Any]:
    """The errors of the branch a `oneOf` value was written for, chosen by its type or kind."""
    if error.validator not in ("oneOf", "anyOf") or not error.context:
        yield error
        return
    branches: dict[Any, list[Any]] = defaultdict(list)
    for child in error.context:
        branches[child.relative_schema_path[0]].append(child)

    def other_kind(errors: list[Any]) -> bool:
        return any(
            (e.validator == "type" and e.validator_value == "null")
            or (
                e.validator in ("const", "enum")
                and list(e.relative_path)[-1:] in (["type"], ["kind"])
            )
            for e in errors
        )

    fitting = [errors for errors in branches.values() if not other_kind(errors)]
    for child in min(fitting or branches.values(), key=len):
        yield from _best(child)


def schema_problems(name: str, document: Any) -> list[tuple[list[Any], str]]:
    """(path, readable message) for every violation."""
    found = []
    for error in validator(name).iter_errors(document):
        for leaf in _best(error):
            path = list(leaf.absolute_path)
            if leaf.validator in ("contains", "maxContains", "minContains"):
                message = "exactly one option must be correct"
            elif leaf.validator == "not" and isinstance(leaf.instance, str):
                match = re.search(leaf.validator_value["pattern"], str(leaf.instance))
                message = (
                    f"{match[0] if match else leaf.instance!r} reads as an option letter or "
                    "all/none of the above"
                )
            else:
                message = leaf.message
                if len(message) > 200:
                    message = f"{message[:120]} ... {message[-60:]}"
            found.append((path, message))
    return sorted(found, key=lambda row: (str(row[0]), row[1]))


def _figures(skill: Skill, lists: Iterator[tuple[str, Any]]) -> Iterator[tuple[str, str]]:
    for field, value in lists:
        yield from blocks.check_blocks(value, field, None)
        for here, block in blocks.iter_blocks(value, field):
            if block.get("type") != "figure":
                continue
            src = str(block.get("src"))
            path = skill.directory / src
            if not svg_safe.SRC.fullmatch(src) or not path.is_file() or path.is_symlink():
                yield f"{here}.src", f"figure file {src} does not exist in {skill.path}"
                continue
            data = path.read_bytes()
            if "sha256" in block and block["sha256"] != hashlib.sha256(data).hexdigest():
                yield f"{here}.sha256", f"is not the digest of {src}"
            try:
                svg_safe.check_svg(data, src)
            except svg_safe.FigureProblem as problem:
                yield f"{here}.src", str(problem)
            for name, message in _curves_by_id(path, data, block):
                yield f"{here}.{name}", message


def _curves_by_id(path: Path, svg: bytes, block: dict) -> Iterator[tuple[str, str]]:
    """Descriptions that call a curve of a function graph by its id in the spec, as `bc_figures`
    writes for a curve without a label. An id of one letter (`f`, `g`) reads as the curve's name."""
    drawn = re.findall(r'data-curve="([^"]*)"', svg.decode("utf-8", "replace"))
    ids = [ident for ident in dict.fromkeys(drawn) if len(ident) > 1]
    if not ids:
        return
    try:  # the spec says which curves have a label; without it none is known to
        curves = read_yaml(path.with_suffix(".yaml"))["curves"]
        ids = [i for i in ids if not any(c["id"] == i and "label" in c for c in curves)]
    except (LoadError, KeyError, TypeError):
        pass
    # the alt text lists the ids bare: "Graph of the curves left and right on the interval ..."
    listed = re.match(
        r"Graph of (?:the curves? )?(.+?) (?:on the interval|with the region)",
        str(block.get("alt", "")),
    )
    bare = {"alt": re.split(", | and ", listed[1]) if listed else []}
    for name in ("alt", "long_description"):
        for ident in ids:
            called = rf"\bcurve {re.escape(ident)}(?![\w-])"
            if ident in bare.get(name, []) or re.search(called, str(block.get(name, ""))):
                message = (
                    f"calls a curve {ident!r}, its id in the spec, which the figure does not show: "
                    "give the curve a label and draw the figure again, or write this text "
                    "yourself, telling the curves apart by what is drawn"
                )
                yield name, message


def _tex(lists: Iterator[tuple[str, Any]], strings: Iterator[tuple[str, str]]) -> Iterator:
    """Formulas outside the closed TeX subset of ADR 0005."""
    texts = list(strings)
    for field, value in lists:
        for here, block in blocks.iter_blocks(value, field):
            kind = block.get("type")
            if kind in ("math-inline", "math-display"):
                if problem := check_tex(str(block.get("tex", ""))):
                    yield f"{here}.tex", problem
            elif kind == "figure":
                for name in ("alt", "long_description", "caption"):
                    if MATH_DELIMITER.search(str(block.get(name, ""))):
                        yield f"{here}.{name}", "a figure description is plain text, not TeX"
            else:
                texts += [(f"{here}.{path}", text) for path, text in all_strings(block)]
    for field, text in texts:
        if problem := check_math_text(text):
            yield field, problem


def _visible(content: Any) -> str:
    """The text a reader sees in a block list."""
    return " ".join(
        segment.text
        for segment in block_segments(content or [], "b")
        if segment.visible
        and segment.field.rsplit(".", 1)[-1] not in ("type", "src", "sha256", "alt")
        and not segment.field.endswith("long_description")
    )


def _question_letters(data: dict[str, Any]) -> set[str]:
    """The letters the passage, the stem or an option uses as a name, in words or in a formula."""
    found: set[str] = set()
    question = [data.get("passage"), data.get("stem")]
    question += [option.get("content") for option in _options(data)]
    for path, text in all_strings(question):
        formulas = [text] if path.endswith(".tex") else []
        formulas += ["".join(span) for span in TEX_SPAN.findall(text)]
        for tex in formulas:
            symbols = re.sub(r"\\[A-Za-z]+", " ", tex)
            found.update(re.findall(r"[A-D]|(?<![A-Za-z])[bcd](?![A-Za-z])", symbols))
        if not path.endswith(".tex"):
            found.update(LETTER_NAMES.findall(TEX_SPAN.sub(" ", text)))
    return found


def _without_code(value: Any) -> Any:
    """A blocks value with its inline code runs blanked."""
    if isinstance(value, list):
        return [_without_code(child) for child in value]
    if isinstance(value, dict):
        if set(value) == {"code"}:
            return " "
        return {key: _without_code(child) for key, child in value.items()}
    return value


def _named_option(text: str, named: set[str]) -> str | None:
    """The first reference to an option that the question's own letters do not explain."""
    if LABELLED_LIST.search(text):
        text = re.sub(r"\([a-d]\)", "", text)
    for pattern in LETTER_REFERENCES:
        for match in pattern.finditer(text):
            letters = set(re.findall(r"(?<![\w'’-])[A-Db-d](?![\w'’-])|(?<=\()a(?=\))", match[0]))
            if not letters or letters - named:
                return match[0].strip(" .;:!?")
    return None


def _references(data: dict[str, Any]) -> Iterator[tuple[str, str]]:
    """Feedback and explanation text of a choice question that names an option."""
    named = _question_letters(data)
    explanation = data.get("explanation")
    shown = list(plain_strings(data))
    shown += [(s.field, s.text) for s in _block_text(iter([("explanation", explanation)]), "")]
    found: dict[str, str] = {}
    for field, text in shown:
        if reference := _named_option(text, named):
            found[field] = reference
    prose = list(plain_strings(data))
    for s in _block_text(iter([("explanation", _without_code(explanation))]), ""):
        if s.ctx not in (CODE, LOG) and s.field.rsplit(".", 1)[-1] not in NOT_PROSE:
            prose.append((s.field, s.text))
    for field, text in prose:
        for match in LONE_LETTER.finditer(TEX_SPAN.sub(" ", text)):
            if match[0] not in named:
                found.setdefault(field, match[0])
    for field, reference in found.items():
        yield field, f"refers to an option by letter or position ({reference!r}); order changes"


def _answer_rules(data: dict[str, Any]) -> Iterator[tuple[str, str]]:
    answer = _answer(data)
    kind = answer.get("kind")
    if kind == "choice":
        options = _options(data)
        correct = sum(option.get("correct") is True for option in options)
        if correct != 1:
            yield "answer.options", f"exactly one option must be correct, found {correct}"
        if len({option.get("id") for option in options}) != len(options):
            yield "answer.options", "option ids repeat"
        seen: dict[str, Any] = {}
        for option in options:
            text = " ".join(_visible(option.get("content")).split())
            if text in seen:
                yield "answer.options", f"options {seen[text]} and {option.get('id')} are the same"
            seen[text] = option.get("id")
            if match := ALL_OR_NONE.search(text):
                yield "answer.options", f"all/none of the above is not allowed ({match[0]!r})"
        return
    accept = [str(value) for value in answer.get("accept") or []]
    near = [str(row.get("value")) for row in _rows(answer.get("near"))]
    if kind == "numeric":
        tolerance = answer.get("tolerance")
        if answer.get("entry") == "sat" and tolerance is not None:
            yield "answer.tolerance", "the SAT entry rules ignore a tolerance; use null"
        # The answer box asks for three places where the tolerance allows them.
        if answer.get("entry") == "plain" and (review.number(tolerance or "0") or 0) < PLACES:
            for value in accept:
                if (key := review.number(value)) is not None and not _terminates(key):
                    yield (
                        "answer.tolerance",
                        f"{value} has no exact decimal form; give a tolerance of at least 0.001",
                    )
                    break
        for value in accept:
            if review.number(value) is None:
                yield "answer.accept", f"{value!r} is not an integer, decimal or fraction"
            elif answer.get("entry") == "sat" and not enterable_numeric_key(value):
                yield "answer.accept", f"{value!r} cannot be entered in the SAT answer box"
            elif answer.get("entry") == "plain" and len(value) > PLAIN_LENGTH:
                yield "answer.accept", f"{value!r} is longer than {PLAIN_LENGTH} characters"
    for value in near:
        try:
            if review.is_correct(answer, value):
                yield "answer.near", f"{value!r} is also accepted as correct"
        except (KeyError, TypeError):
            return  # a malformed answer; the schema names it
    if len(set(near)) != len(near):
        yield "answer.near", "values repeat"


def _terminates(value: Fraction) -> bool:
    """Whether the number can be typed exactly as a decimal."""
    rest = value.denominator
    for factor in (2, 5):
        while rest % factor == 0:
            rest //= factor
    return rest == 1


def _agrees(answer: dict[str, Any], solved: Any) -> bool:
    """Whether a machine check found the key. A float or mpf may also miss it by rounding."""
    if review.is_correct(answer, str(solved)):
        return True
    computed = isinstance(solved, float) or type(solved).__name__ == "mpf"
    value = review.number(str(solved)) if computed else None
    if value is None or answer["kind"] != "numeric":
        return False
    tolerance = review.number(answer.get("tolerance") or "0") or 0
    keys = (review.number(key) for key in answer["accept"])
    return any(
        abs(value - key) <= tolerance + FLOAT_SLACK * (abs(key) or 1)
        for key in keys
        if key is not None
    )


def _machine(skill: Skill, data: dict[str, Any]) -> str | None:
    """Run the hook of a hand-written item with a machine check.

    `bc.u3_chain:s01` is `CHECKS["s01"]` in `apcy.trainer.templates.bc.u3_chain`, a function of the
    printed question (passage, stem, options by id, format) that returns the answer by another way.
    """
    hook = str(data["check"].get("hook"))
    module_name, _, name = hook.partition(":")
    try:
        solve = import_module(f"apcy.trainer.templates.{module_name}").CHECKS[name]
    except (ImportError, AttributeError, KeyError):
        return f"machine check {hook!r} is not a CHECKS entry under apcy.trainer.templates"
    answer = data["answer"]
    printed = SimpleNamespace(
        passage=data.get("passage"),
        stem=data["stem"],
        options={o["id"]: o["content"] for o in _options(data)},
        format=answer.get("format") or answer.get("unit"),
    )
    try:
        solved = solve(printed)
        agrees = _agrees(answer, solved)
    except Exception as error:  # the hook is author code; report it and keep checking
        return f"machine check {hook!r} failed: {error!r}"
    return None if agrees else f"machine check {hook!r} got {solved}, not the key"


def _item_rules(
    rules: Rules, skill: Skill, item: Item, traps: set[str], pack: str | None = None
) -> Iterator[tuple[str, str]]:
    """`pack` names a dropped pack the item is for, whose ids are its own (ADR 0010 section 3.5)."""
    data = item.data
    if pack:
        if not re.fullmatch(rf"x-{re.escape(pack)}-\d{{3}}", item.id):
            yield "id", f"an id in the pack {pack} looks like x-{pack}-001"
    elif not re.fullmatch(rf"{re.escape(skill.id)}-{ID_FORMS[item.origin]}", item.id):
        form = {"authored": "s01", "drill": "d01", "template": "t1m-001"}[item.origin]
        yield "id", f"an id in {skill.id} looks like {skill.id}-{form}"
    tags = data.get("tags") if isinstance(data.get("tags"), dict) else {}
    if skill.program == "cy":
        objectives = tags.get("lo") or []
        if not objectives:
            yield "tags.lo", "needs at least one learning objective"
        for objective in objectives:
            if objective not in rules.objectives[skill.id]:
                yield "tags.lo", f"unknown learning objective {objective!r} for {skill.id}"
        if tags.get("code") not in rules.codes:
            yield "tags.code", f"{tags.get('code')!r} is not an assessed skill code"
    for row in [*_options(data), *_rows(_answer(data).get("near"))]:
        if row.get("trap") is not None and row["trap"] not in traps:
            yield "answer", f"trap {row['trap']!r} is not on this skill's sheet.yaml"
    yield from _answer_rules(data)
    if _answer(data).get("kind") == "choice":
        yield from _references(data)
    yield from _figures(skill, block_lists(data))
    if skill.program != "cy":
        for field, problem in _tex(block_lists(data), plain_strings(data)):
            detail = problem if isinstance(problem, str) else problem.detail
            yield field, f"TeX outside the subset: {detail}"
    check = data.get("check")
    if item.origin == "authored" and isinstance(check, dict) and check.get("kind") == "machine":
        try:
            if message := _machine(skill, data):
                yield "check.hook", message
        except (KeyError, TypeError):
            pass  # a malformed item; the schema check names it


def _text_rules(
    rules: Rules, skill: Skill, segments: list[Segment], relative: str
) -> Iterator[str]:
    """The repository's safety, registry and broken-text checks."""
    space = namespace(skill)
    keys = [(space, s.text, s.ctx, s.file_field, s.inline_code) for s in segments]
    unread = [s for s, key in zip(segments, keys, strict=True) if key not in rules.clean]
    found = list(_read_text(rules, space, unread, relative))
    if not found:
        rules.clean.update(keys)
    yield from found


def _read_text(rules: Rules, space: str, segments: list[Segment], relative: str) -> Iterator[str]:
    denied = rules.trainer_denied if space == content_lint.TRAINER else rules.denied
    yield from content_lint.segment_safety(segments, relative, rules.lexicon, denied)
    if rules.registry:
        yield from content_lint.segment_ownership(
            rules.registry, space, segments, relative, rules.lexicon, rules.leaks
        )
    for segment in segments:
        problems = content_lint.broken_text(segment.text)
        for problem in problems:
            yield f"{relative}: {segment.field}: text contains {problem}"
        if match := APP_MARKS.search(scan_text(segment.text)):
            yield f"{relative}: {segment.field}: prohibited app mark {match[0]!r}"


def _words(text: str) -> set[str]:
    return set(content_lint.WORD.findall(scan_text(text).casefold()))


def _cyber_words(rules: Rules, data: dict[str, Any]) -> Iterator[tuple[str, str]]:
    """The exam style rules for absolute words in options and production words in explanations."""
    for option in _options(data):
        for word in sorted(_words(_visible(option.get("content"))) & rules.absolute):
            yield f"answer.options.{option.get('id')}", f"contains flagged absolute word {word!r}"
    for word in sorted(_words(_visible(data.get("explanation"))) & rules.production):
        yield "explanation", f"contains production word {word!r}"


def option_stats(items: list[Item]) -> dict[str, Any]:
    """Level and key-position counts and longest keys over choice items."""
    levels: Counter[str] = Counter()
    positions: Counter[str] = Counter()
    longest = choices = 0
    for item in items:
        levels[str(item.data.get("difficulty"))] += 1
        options = _options(item.data)
        if not options:
            continue
        choices += 1
        lengths = [len(" ".join(_visible(o.get("content")).split())) for o in options]
        for option, length in zip(options, lengths, strict=True):
            if option.get("correct") is True:
                positions[str(option.get("id"))] += 1
                longest += length == max(lengths) and lengths.count(length) == 1
    return {
        "total": len(items),
        "choices": choices,
        "longest": longest,
        "levels": levels,
        "positions": positions,
    }


def rw_target(skill: Skill) -> int:
    return RW_TARGETS.get(skill.id, RW_TARGET)


def _level_shares(skill: Skill, stats: dict[str, Any], report: Report) -> None:
    """A skill at its target holds a quarter of the target at each level; what it has beyond that
    is free. Short of the target, a lopsided start is only noted."""
    total, levels = stats["total"], stats["levels"]
    target = rw_target(skill)
    need = -(-target * LEVEL_SHARE_PERCENT // 100)
    if total >= target:
        for level in ("easy", "medium", "hard"):
            if levels[level] < need:
                report.add(
                    f"{skill.path}/items.yaml",
                    f"only {levels[level]} items are {level}; a skill with {target} or more "
                    f"needs at least {need} of each level",
                )
    elif total >= STATS_MINIMUM and any(
        levels[level] * 100 < total * LEVEL_SHARE_PERCENT for level in ("easy", "medium", "hard")
    ):
        report.warnings.append(
            f"{skill.id}: easy {levels['easy']}, medium {levels['medium']}, hard {levels['hard']} "
            f"so far; each level needs {need} once the skill has {target}"
        )


def _balance(bank: Bank, skill: Skill, report: Report) -> None:
    _shape(skill, report)
    path = f"{skill.path}/items.yaml"
    if skill.program == "cy":
        unit = [
            item
            for other in bank.skills.values()
            if other.row["group"] == skill.row["group"]
            for item in [*other.of("authored"), *other.of("drill")]
        ]
        stats = option_stats(unit)
        limit = CYBER_LONGEST_KEY_PERCENT
        if stats["choices"] >= STATS_MINIMUM and stats["longest"] * 100 > stats["choices"] * limit:
            report.add(
                path,
                f"keys are the longest option in {stats['longest']} of {stats['choices']} items "
                f"of {skill.row['group']} (limit {limit}%)",
            )
    if skill.program != "sat-rw":
        return
    stats = option_stats(skill.of("authored"))
    _level_shares(skill, stats, report)
    if stats["choices"] >= STATS_MINIMUM:
        if stats["longest"] * 100 > stats["choices"] * LONGEST_KEY_PERCENT:
            report.add(
                path,
                f"the key is the longest option in {stats['longest']} of {stats['choices']} items "
                f"(limit {LONGEST_KEY_PERCENT}%)",
            )


def _run_in_choices(lists: Iterator[tuple[str, Any]]) -> Iterator[str]:
    """The paragraphs of a worked example that hold choices run together with " / "."""
    for field, value in lists:
        if field.startswith(tuple(f"{part}[" for part in EXAMPLES)):
            for here, block in blocks.iter_blocks(value, field):
                text = str(block.get("text", ""))
                if block.get("type") == "paragraph" and len(RUN_IN.findall(text)) > 1:
                    yield here


def _shape(skill: Skill, report: Report) -> None:
    """A template's keys win at no rule of shape in ``distract.RULES`` more often than chance
    explains, at any level or over all of them (ADR 0010, C33): at most n/4 + 3·√(3n)/4 of n."""
    asked: dict[tuple[str, str], list[list]] = defaultdict(list)
    for item in skill.of("template"):
        answer = item.data["answer"]
        if answer["kind"] != "choice":
            continue
        options = sorted(answer["options"], key=lambda option: not option["correct"])
        template = item.id.rsplit("-", 2)[1][:-1]  # bc-u3-chain-t1e-001 is of t1
        for level in (item.data["difficulty"], "all levels"):
            asked[template, level].append([option["content"] for option in options])
    for (template, level), questions in asked.items():
        count = len(questions)
        limit = count / 4 + 3 * (3 * count) ** 0.5 / 4
        for rule, score in distract.RULES:
            wins = 0.0
            for options in questions:
                scores = score(options)
                if scores[0] == max(scores):  # the key is first; a tie is shared
                    wins += 1 / scores.count(scores[0])
            if wins > limit:
                report.add(
                    f"{skill.path}/items.yaml",
                    f"{template} {level}: picking {rule} finds {wins:.1f} of {count} keys "
                    f"(limit {limit:.1f})",
                )


def _check_sheet(rules: Rules, bank: Bank, skill: Skill, report: Report) -> None:
    sheet = skill.sheet
    path = f"{skill.path}/sheet.yaml"
    for where, message in schema_problems("trainer-sheet", sheet):
        report.add(path, f"{format_path(where)}: {message}")
    if not isinstance(sheet, dict):
        return
    if sheet.get("skill") != skill.id:
        report.add(path, f"skill: expected {skill.id}")
    ids = [trap.get("id") for trap in _rows(sheet.get("traps"))]
    if len(set(map(str, ids))) != len(ids):
        report.add(path, "traps: ids repeat")
    written = {item.id for item in skill.of("authored")}
    for check in sheet.get("checks") or []:
        if check not in written:
            report.add(path, f"checks: {check} is not a hand-written item of {skill.id}")
    for other in sheet.get("see_also") or []:
        if other not in bank.skills:
            report.add(path, f"see_also: unknown skill {other!r}")
    words = len(_visible(sheet.get("key_idea")).split())
    if words > KEY_IDEA_WORDS:
        report.add(path, f"key_idea: {words} words (limit {KEY_IDEA_WORDS})")
    lists, strings = _sheet_parts(sheet)
    for field in _run_in_choices(iter(lists)):
        report.add(path, f'{field}: give each choice its own paragraph instead of " / "')
    for field, message in _figures(skill, iter(lists)):
        report.add(path, f"{field}: {message}")
    if skill.program != "cy":
        for field, problem in _tex(iter(lists), iter(strings)):
            detail = problem if isinstance(problem, str) else problem.detail
            report.add(path, f"{field}: TeX outside the subset: {detail}")
    report.problems.extend(_text_rules(rules, skill, sheet_segments(sheet), path))


def _file_schema(skill: Skill, report: Report) -> dict[int, list[tuple[str, str]]]:
    """File-level schema problems are added at once; item problems come back by position."""
    path = f"{skill.path}/items.yaml"
    by_item: dict[int, list[tuple[str, str]]] = defaultdict(list)
    for where, message in schema_problems("trainer-item", skill.document):
        if where[:1] == ["items"] and len(where) > 1:
            by_item[where[1]].append((format_path(where[2:]), message))
        else:
            report.add(path, f"{format_path(where)}: {message}")
    if isinstance(skill.document, dict) and skill.document.get("skill") != skill.id:
        report.add(path, f"skill: expected {skill.id}, the directory's name")
    return by_item


def check_skill(rules: Rules, bank: Bank, skill: Skill, report: Report) -> None:
    schema = _file_schema(skill, report) if skill.document is not None else {}
    traps = set()
    if isinstance(skill.sheet, dict):
        traps = {str(trap.get("id")) for trap in _rows(skill.sheet.get("traps"))}
    seen: set[str] = set()
    position = 0
    for item in skill.items:
        problems: list[tuple[str, str]] = []
        if item.origin == "authored":
            problems += schema.get(position, [])
            position += 1
        elif item.origin == "drill" or item.id.endswith("-001"):
            # The engine holds every variant to the pack schema as it proves it.
            document = {"schema_version": 1, "skill": skill.id, "items": [item.data]}
            problems += [
                (format_path(where[2:]), message)
                for where, message in schema_problems("trainer-item", document)
            ]
        if item.id in seen:
            problems.append(("id", "is used by two items"))
        seen.add(item.id)
        try:
            found = list(_item_rules(rules, skill, item, traps))
            if skill.program == "cy":
                found += _cyber_words(rules, item.data)
        except (KeyError, TypeError, AttributeError, ValueError):
            if not problems:
                raise
            found = []  # the schema problems already say what is malformed
        # The schema and the rules can both see one fault; the schema's line comes first.
        fields = {field for field, _ in problems}
        problems += [(field, message) for field, message in found if field not in fields]
        for field, message in problems:
            report.add(item.path, f"{field}: {message}", item.id, item.line)
        if revision := bank.withdrawal(item.id, item.data.get("rev")):
            if item.origin == "authored":
                report.add(
                    item.path,
                    f"rev {item.data.get('rev')} is withdrawn ({revision['reason']}); raise rev "
                    "or remove the item",
                    item.id,
                    item.line,
                )
        if item.origin != "drill":  # the repository gates read study/drills where it lives
            # A variant has no file and line of its own, so the message names it.
            where = f"{item.path}: {item.id}" if item.origin == "template" else item.path
            report.problems += _text_rules(rules, skill, item_segments(item.data), where)
    if skill.sheet is not None:
        _check_sheet(rules, bank, skill, report)
    lock.check_lock(bank, skill, report)
    review.check_review(skill, report)
    _balance(bank, skill, report)


def _names(data: dict[str, Any]) -> set[str]:
    """Capitalized runs of two words or more in a passage: people, places and organizations."""
    text = _visible(data.get("passage"))
    found = set()
    for match in NAME_RUN.finditer(text):
        words = match[0].split()
        while words and words[0] in OPENERS:
            words.pop(0)
        if len(words) > 1:
            found.add(" ".join(words))
    return found


def _repeated_names(bank: Bank, selected: set[str], report: Report) -> None:
    owners: dict[str, list[str]] = defaultdict(list)
    for skill in bank.skills.values():
        for item in skill.of("authored"):
            for name in _names(item.data):
                owners[name].append(item.id)
    for name, ids in sorted(owners.items()):
        if len(ids) > 1 and selected & set(ids):
            report.warnings.append(f"name {name!r} appears in the passages of {' '.join(ids)}")


def _duplicates(bank: Bank, skills: list[Skill], report: Report) -> None:
    items = {item.id: item for skill in bank.skills.values() for item in skill.items}
    selected = {item.id for skill in skills for item in skill.items}
    if not selected:
        return
    result = similar.compare(
        bank.root, [(item.data, item.origin) for item in items.values()], selected
    )
    report.problems.extend(result.errors)
    for match in result.failing:
        item = items[match.item]
        other = match.other if match.source == "trainer" else f"mock {match.source} {match.other}"
        report.add(
            item.path,
            f"near-duplicate of {other} ({match.view} score {match.score:.2f})",
            item.id,
            item.line,
        )
    for source in similar.SOURCES:
        if match := result.highest.get(source):
            report.warnings.append(
                f"highest against {source}: {match.score:.2f} ({match.view}) "
                f"{match.item} and {match.other}"
            )


# What a worker reads; it is forked with the bank in memory, so none of it is sent.
_reading: tuple[Rules, Bank]


def _check_one(skill_id: str) -> Report:
    rules, bank = _reading
    report = Report()
    check_skill(rules, bank, bank.skills[skill_id], report)
    return report


def _check_skills(rules: Rules, bank: Bank, skills: list[Skill], report: Report) -> None:
    """`check_skill` of each skill, several at a time, reported in the order of `skills`."""
    global _reading
    _reading = rules, bank
    ids = [skill.id for skill in skills]
    workers = min(8, os.cpu_count() or 1, len(ids))
    if workers < 2:
        found = list(map(_check_one, ids))
    else:
        with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
            found = list(pool.map(_check_one, ids))
    for one in found:
        report.problems += one.problems
        report.warnings += one.warnings


def check(root: Path, targets: list[str] | None = None) -> tuple[Bank, Report]:
    bank, report = load(root, targets=targets)
    skills = select(bank, targets or [], report)
    rules = Rules(root)
    report.problems.extend(rules.errors)
    _check_skills(rules, bank, skills, report)
    _repeated_names(bank, {item.id for skill in skills for item in skill.items}, report)
    _duplicates(bank, skills, report)
    report.problems = list(dict.fromkeys(report.problems))
    return bank, report


def style_errors(root: Path) -> list[str]:
    """Trainer text for `apcy lint style`."""
    if not (root / "trainer/skills.json").is_file():
        return []
    bank, report = load(root)
    rules = Rules(root)
    errors = list(report.problems)
    for skill in bank.skills.values():
        for item in skill.items:
            if item.origin == "drill":
                continue
            where = f"{item.path}: {item.id}"
            for segment in item_segments(item.data):
                errors += [
                    f"{item.path}: {segment.field}: text contains {problem}"
                    for problem in content_lint.broken_text(segment.text)
                ]
            for field, message in _answer_rules(item.data):
                if "all/none" in message:
                    errors.append(f"{where}: {field}: {message}")
            if skill.program == "cy":
                errors += [f"{where}: {f}: {m}" for f, m in _cyber_words(rules, item.data)]
        balance = Report()
        _balance(bank, skill, balance)
        errors += balance.problems
    return errors
