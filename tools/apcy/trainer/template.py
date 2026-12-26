r"""Question templates: ``draw`` makes a question and its key, ``solve`` proves the key.

A template lives in ``templates/<program>/<module>.py`` and is found there; nothing lists it.
The build draws ``COUNT`` numbered variants per level, or fewer where the template says so, and
``solve`` must reach each key again from nothing but what the learner sees. A complete module::

    from random import Random

    import mpmath

    from apcy.trainer import distract, mathread, mathwrite
    from apcy.trainer.template import Draft, Printed, Template, formulas, math

    SKILL = "bc-u2-power-rule"

    def draw(rng: Random, level: str) -> Draft:
        a, n = rng.randint(2, 9), rng.randint(2, 6)
        # Easy evaluates at a small positive number; medium makes the signs of powers matter.
        x = rng.choice((2, 3) if level == "easy" else (-3, -2, 4, 5))
        key = a * n * x ** (n - 1)
        answer = distract.choices(
            key,
            [
                (a * x ** (n - 1), "The power was not brought down as a factor."),
                (a * n * x**n, "The power was not lowered by one."),
                (a * x**n, "This is the function's value, not its derivative."),
                (n * x ** (n - 1), "The coefficient was dropped."),
            ],
            why="Differentiate with the power rule, then substitute.",
        )
        return Draft(
            stem=[math(f"f(x) = {mathwrite.term(a, mathwrite.power('x', n))}"),
                  math(f"f'({x})")],
            answer=answer,
            explanation=[math(f"f'({x}) = {key}")],
        )

    def solve(q: Printed) -> mpmath.mpf:
        definition, wanted = formulas(q.stem)
        _, _, f = mathread.read_function(definition)
        _, order, at = mathread.read_point(wanted)
        return mathread.derivative(f, at(), order)  # another method: finite differences

    TEMPLATES = [Template(key="t1", version=1, levels=("easy", "medium"),
                          draw=draw, solve=solve, est_seconds=45,
                          author="sonnet-5.6")]  # name the model that wrote it

Rules for authors:

* ``solve`` gets a :class:`Printed`: stem, passage, option contents and the format hint. It returns
  the value (``Fraction``, ``mpf`` or the exact string) or, for choices, a list of option ids. It
  must use a different method from ``draw`` and must not import what made the key.
* Options may mix numbers with ``\infty`` and ``-\infty``. The solver of such a choice returns
  the ids it finds right, or the value, ``mpmath.inf`` or ``-mpmath.inf`` when it is infinite.
* Of options in words (anything but a number, a formula, an equation or plain arithmetic such as
  ``2^10`` or ``3 × 4``), judge every one and return the list of ids that are right. The engine
  refuses the variant unless that list holds exactly one, the key's.
* When several values can satisfy the stem (a root, an antiderivative, a point on a curve),
  test every option in the same way. Do not compute one value and look for it, and never return
  the nearest option: when nothing fits, fail.
* The engine also runs ``solve`` with the options in reverse order, so a solver must not rely on
  their order.
* A read formula is called by keyword, ``f(x=2, n=3)``. Positional values are taken in the
  alphabetical order of the variables.
* Raise :class:`Reject` in ``draw`` to throw away an ambiguous draw. Anything ``solve`` raises,
  ``Reject`` included, fails the variant.
* Use only ``rng`` for chance, and never iterate over a set of strings: output must be identical
  from run to run. Templates read no files.
* A variant whose printed question repeats an earlier one is redrawn. So is one whose passage and
  stem repeat an earlier one of its level, unless ``Draft.identity`` is set: set it wherever the
  print has incidental parts, so that two variants cannot ask the same thing.
* Where the draw holds fewer than ``COUNT`` different questions, set ``Template.count``: a number,
  or one for each level. Never pad a level with variants that differ only in names.
* Raise ``version`` whenever the output changes. ``apcy trainer check`` compares it with the
  skill's lock.json and refuses a silent change, and it asks for new blind solves.
* Set ``Template.author`` to the model that wrote the template. Another model line solves blind
  one variant of each level and of each question the level asks: the last paragraph of the stem
  (or its last formula), numbers aside. So write that paragraph without drawn names.

Comparisons: integers, fractions and strings are exact. An ``mpf`` matches within 1e-12
(relative above 1), and every wrong option or ``near`` value must lie more than 1e-11 away.
"""

from __future__ import annotations

import ast
import fcntl
import hashlib
import json
import os
import platform
import re
import sys
import tempfile
import time
from collections.abc import Callable, Collection, Iterator, Sequence
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from fractions import Fraction
from functools import lru_cache, partial
from itertools import count
from pathlib import Path
from random import Random
from types import ModuleType
from typing import Any

import mpmath

from apcy.mathtex import check_tex, split_math
from apcy.package import canonical_json
from apcy.schemas import schema_dir, schema_errors
from apcy.trainer import mathread, mathwrite

_STARTED = time.time_ns()  # the modules this process runs are as they were by now
ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_ROOT = Path(__file__).with_name("templates")
SOURCE_ROOT = Path(__file__).resolve().parents[2]
# Where proved templates are kept, by a name of everything they were proved from. A fresh tree has
# none. `tools/verify_local.py` names a place outside its throwaway tree, to prove nothing twice.
CACHE_DIR = Path(os.environ.get("APCY_TEMPLATE_CACHE") or ROOT / "build/trainer-cache")
LOCKFILE = ROOT / "uv.lock"  # the versions of every package a template can use
LEVELS = {"easy": "e", "medium": "m", "hard": "h"}
COUNT = 40  # variants of a level, unless a template declares fewer
# Draws allowed for one variant before the template is said to be unable to fill it.
ATTEMPTS = 1000
PREFIXES = {"cy": "cy-", "bc": "bc-", "sat_math": "sat-m-"}
_NUMERIC = re.compile(r"-?(?:\d+(?:\.\d+)?|\d+/[1-9]\d*)")
# Simple arithmetic inside words: whole numbers, with or without thousands separators, powers and
# products.
_WHOLE = r"(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)"
_POWER = rf"{_WHOLE}(?:\s*\^\s*(?:\{{{_WHOLE}\}}|{_WHOLE}))?"
_TIMES = r"(?:×|·|\*|\\times|\\cdot)"
_ARITHMETIC = re.compile(rf"(?<![\w.]){_POWER}(?:\s*{_TIMES}\s*{_POWER})*")
_OPTION_IDS = ("a", "b", "c", "d")
# Agreeing points after which two options are taken for the same: a series costs a second a point.
_AGREEING = 12
# Where formula options are compared with each other: both signs over several scales, with small
# integers for factorials. There are many so that a narrow common domain still holds two.
_PROBES = (
    *(Fraction(value) for value in ("0.3", "1.7", "2.9", "-1.3", "5.1")),
    *(Fraction(n) for n in range(13)),
    *(
        scale * (2 * Fraction(k * 6180339 % 10**7, 10**7) - 1)
        for k in range(1, 41)
        for scale in (Fraction(1, 20), 1, 10, 100, 1000)
    ),
)


class Reject(ValueError):
    """A draw that would make a trivial or ambiguous question. Only ``draw`` may raise it."""


# -- blocks ----------------------------------------------------------------------

Block = dict[str, Any]


def paragraph(text) -> Block:
    return {"type": "paragraph", "text": text}


def math(tex: str, display: bool = False) -> Block:
    """A formula block (Calculus and SAT only)."""
    return {"type": "math-display" if display else "math-inline", "tex": tex}


def code(text: str) -> Block:
    """A listing or command (Cybersecurity only, as are ``log`` and ``bullets``)."""
    return {"type": "code", "text": text}


def log(lines: Sequence[str]) -> Block:
    return {"type": "log", "rows": [{"n": n, "text": text} for n, text in enumerate(lines, 1)]}


def bullets(items: Sequence[str]) -> Block:
    return {"type": "list", "style": "unordered", "items": list(items)}


def table(columns: Sequence[str], rows: Sequence[Sequence[str]]) -> Block:
    return {"type": "table", "columns": list(columns), "rows": [list(row) for row in rows]}


def as_blocks(value) -> list[Block]:
    if isinstance(value, str):
        return [paragraph(value)]
    if isinstance(value, dict):
        return [value]
    return [paragraph(part) if isinstance(part, str) else part for part in value]


def _inline(value) -> str:
    if isinstance(value, str):
        return value
    return "".join(run if isinstance(run, str) else next(iter(run.values())) for run in value)


def plain_text(blocks: Sequence[Block]) -> str:
    """The words and formulas of blocks, one line per block, list item or row."""
    lines = []
    for block in blocks or ():
        kind = block["type"]
        if kind == "paragraph":
            lines.append(_inline(block["text"]))
        elif kind == "code":
            lines.append(block["text"])
        elif kind == "log":
            lines.extend(row["text"] for row in block["rows"])
        elif kind == "list":
            lines.extend(_inline(item) for item in block["items"])
        elif kind == "table":
            for row in (block["columns"], *block["rows"]):
                lines.append(" | ".join(_inline(cell) for cell in row))
        elif kind in ("math-inline", "math-display"):
            lines.append(block["tex"])
        else:
            raise ValueError(f"no plain text for a {kind} block")
    return "\n".join(lines)


def formulas(blocks: Sequence[Block]) -> list[str]:
    """The TeX of every formula block and of every ``\\(...\\)`` span in the text."""
    found = []
    for block in blocks or ():
        if block["type"] in ("math-inline", "math-display"):
            found.append(block["tex"])
        else:
            found.extend(_spans(block))
    return found


def _spans(value) -> list[str]:
    if isinstance(value, str):
        split = split_math(value)
        if not isinstance(split, list):
            raise ValueError(f"{split.detail} in {value!r}")
        return [tex for _, tex, _ in split]
    if isinstance(value, dict):
        # Listings and logs are literal text.
        if value.get("type") in ("code", "log"):
            return []
        value = [child for name, child in value.items() if name not in ("type", "tex")]
    if isinstance(value, list):
        return [tex for child in value for tex in _spans(child)]
    return []


# -- what a template gives and gets ------------------------------------------------


@dataclass(frozen=True)
class Option:
    content: Any  # text or blocks
    feedback: str
    correct: bool = False
    trap: str | None = None


@dataclass(frozen=True)
class Choices:
    """Four options, one correct. "fixed" keeps their order, as for a ladder of numbers."""

    options: tuple[Option, ...]
    order: str = "shuffle"


@dataclass(frozen=True)
class Near:
    """A wrong typed value that earns its own feedback."""

    value: str
    feedback: str
    trap: str | None = None


@dataclass(frozen=True)
class Numeric:
    accept: int | Fraction | str
    near: tuple[Near, ...] = ()
    tolerance: str | None = None
    entry: str = "plain"
    unit: str | None = None


@dataclass(frozen=True)
class Short:
    accept: str
    format: str
    near: tuple[Near, ...] = ()
    normalize: str = "exact"
    keyboard: str = "text"


@dataclass(frozen=True)
class Draft:
    stem: Any
    answer: Choices | Numeric | Short
    explanation: Any
    passage: Any = None
    # What is being asked, when the printed text holds incidental detail.
    identity: str | None = None


@dataclass(frozen=True, slots=True)
class Printed:
    """What the learner sees, and nothing else."""

    stem: tuple[Block, ...]
    passage: tuple[Block, ...] | None
    options: tuple[tuple[str, tuple[Block, ...]], ...]
    format_hint: str | None


Answer = str | Fraction | mpmath.mpf | list[str]


@dataclass(frozen=True)
class Template:
    key: str
    version: int
    levels: tuple[str, ...]
    draw: Callable[[Random, str], Draft]
    solve: Callable[[Printed], Answer]
    est_seconds: int | dict[str, int] = 60  # to answer one; a dict names every level
    lo: tuple[str, ...] = ()
    code: str | None = None
    # Provenance: the drill a port came from, else the author.
    drill: str | None = None
    author: str = "template"
    count: int | dict[str, int] = COUNT  # variants of a level; a dict names every level
    # The earlier version whose seeds a later one keeps, so that its unchanged forms print the same.
    seed_version: int | None = None

    def wanted(self, level: str) -> int:
        return self.count[level] if isinstance(self.count, dict) else self.count

    def seconds(self, level: str) -> int:
        return self.est_seconds[level] if isinstance(self.est_seconds, dict) else self.est_seconds


@dataclass(frozen=True)
class Failure:
    skill: str
    template: str
    level: str
    variant: int | None
    message: str

    def __str__(self) -> str:
        where = " ".join(part for part in (self.skill, self.template, self.level) if part)
        if self.variant is not None:
            where += f" variant {self.variant}"
        return f"{where}: {self.message}"


@dataclass
class Build:
    variants: dict[str, list[dict]] = field(default_factory=dict)
    failures: list[Failure] = field(default_factory=list)
    # skill -> template key -> the author the template names.
    authors: dict[str, dict[str, str]] = field(default_factory=dict)


# -- sources -------------------------------------------------------------------


def _module_file(name: str) -> Path | None:
    path = SOURCE_ROOT.joinpath(*name.split("."))
    if path.with_suffix(".py").is_file():
        return path.with_suffix(".py")
    if (path / "__init__.py").is_file():
        return path / "__init__.py"
    return None


def _stamp(path: Path) -> tuple:
    stat = path.stat()
    return path, stat.st_mtime_ns, stat.st_size


@lru_cache(maxsize=None)
def _imports(stamp: tuple) -> tuple[Path, ...]:
    """The repository source files that a file imports, its packages included."""
    path = stamp[0]
    names = []
    for node in ast.walk(ast.parse(path.read_bytes(), str(path))):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                base = path.parents[node.level - 1].relative_to(SOURCE_ROOT).parts
                module = ".".join([*base, module] if module else base)
            names.append(module)
            names.extend(f"{module}.{alias.name}" for alias in node.names)
    found = []
    for name in names:
        if name.split(".")[0] != "apcy":
            continue
        parts = name.split(".")
        for end in range(1, len(parts) + 1):
            file = _module_file(".".join(parts[:end]))
            if file and file not in found:
                found.append(file)
    return tuple(found)


def source_closure(*paths: Path) -> list[Path]:
    """The files and everything in the repository they import, directly or not."""
    seen: set[Path] = set()
    waiting = [Path(path).resolve() for path in paths]
    while waiting:
        path = waiting.pop()
        if path not in seen:
            seen.add(path)
            waiting.extend(_imports(_stamp(path)))
    return sorted(seen)


@lru_cache(maxsize=None)
def _file_digest(stamp: tuple) -> str:
    return hashlib.sha256(stamp[0].read_bytes()).hexdigest()


def _drawings(program: str) -> list[Path]:
    """The drawings and drawing specs of a program's content. Today only the machine checks of the
    written items read them back, and those are never kept; a template's proof that reads one
    finds it in its name."""
    folder = ROOT / "trainer/content" / program.replace("_", "-")
    return sorted(folder.glob("*/figures/*"))


def _drawings_digest(program: str) -> str:
    rows = [f"{path.relative_to(ROOT)} {_file_digest(_stamp(path))}" for path in _drawings(program)]
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()


@lru_cache(maxsize=None)
def _interpreter() -> tuple[str, ...]:
    """What runs a template besides files: the interpreter, its arithmetic and the machine's."""
    libc = " ".join(platform.libc_ver())
    flags = f"optimize {sys.flags.optimize}"
    return sys.version, platform.machine(), libc, flags, mpmath.__version__, mpmath.libmp.BACKEND


def _cache_key(path: Path, key: str, drawings: str) -> str:
    """A name for one template's output: everything that could change it."""
    sources = source_closure(path, Path(__file__))
    schemas = sorted(schema_dir().glob("*.schema.json"))
    parts = [key, str(COUNT), str(ATTEMPTS), *_interpreter(), _file_digest(_stamp(LOCKFILE))]
    parts.append(f"{path.parent.name}/{path.name}")
    parts.append(drawings)
    parts.extend(_file_digest(_stamp(file)) for file in (*sources, *schemas))
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def _read(stored: Path | None) -> list[dict] | None:
    """The items a kept file holds; None unless it is whole and says it is the result asked for."""
    if stored is None:
        return None
    try:
        header, body = stored.read_bytes().split(b"\n", 1)
    except (OSError, ValueError):
        return None
    if header != f"{stored.stem} {hashlib.sha256(body).hexdigest()}".encode():
        return None
    with suppress(OSError):
        os.utime(stored)  # whoever prunes the place keeps what is still used
    return json.loads(body)


def _keep(stored: Path, items: list[dict]) -> None:
    """Write the whole file beside its place and move it in, so that no reader sees a part."""
    body = json.dumps(items, ensure_ascii=False, separators=(",", ":")).encode()
    stored.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("wb", dir=stored.parent, suffix=".tmp", delete=False) as out:
        out.write(f"{stored.stem} {hashlib.sha256(body).hexdigest()}\n".encode() + body)
    os.replace(out.name, stored)


# A proof may be kept only if its name covers every file that went into it. While a template runs,
# the files it opens are listed here.
_opened: list[str] | None = None


def _note(event: str, args: tuple) -> None:
    if _opened is not None and event == "open" and isinstance(args[0], str):
        _opened.append(args[0])


@contextmanager
def _watching() -> Iterator[list[str]]:
    global _opened
    if not getattr(_watching, "installed", False):
        sys.addaudithook(_note)  # for the life of the process: it cannot be taken out
        _watching.installed = True
    before, _opened = _opened, []
    try:
        yield _opened
    finally:
        _opened = before


def _unnamed(path: Path, opened: list[str]) -> list[str]:
    """The files of the repository among ``opened`` that the name of this proof does not cover."""
    named = {*source_closure(path, Path(__file__)), *_drawings(path.parent.name)}
    named.update(schema_dir().glob("*.schema.json"))
    found = set()
    for name in set(opened):
        file = Path(os.path.abspath(name))
        if file.parent.name == "__pycache__":  # Python reading what it compiled from a source
            file = file.parents[1] / f"{file.name.split('.')[0]}.py"
        installed = any(file.is_relative_to(at) for at in (sys.prefix, sys.base_prefix))
        if file.is_relative_to(ROOT) and not installed and file not in named:
            found.add(file.relative_to(ROOT).as_posix())
    return sorted(found)


def _edited(path: Path, begun: int) -> bool:
    """Whether a source changed while this process ran, so that the proof may not be of what the
    name was made from: ``path`` is read anew by each build, the rest is imported once."""
    path = path.resolve()
    others = {*source_closure(path, Path(__file__)), *schema_dir().glob("*.schema.json")} - {path}
    return path.stat().st_ctime_ns > begun or any(
        file.stat().st_ctime_ns > _STARTED for file in others
    )


def _fixed(function: Callable, *args):
    """Call template code at one precision, whatever an earlier template left behind."""
    with mpmath.workdps(mathread.DPS):
        return function(*args)


_loaded = count()


def load(path: Path):
    """A fresh copy of a template module, sharing no globals with any other copy."""
    name = f"apcy_template_{path.parent.name}_{path.stem}_{next(_loaded)}"
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    _fixed(exec, compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def discover(root: Path = TEMPLATE_ROOT) -> list[Path]:
    """Template modules under ``<root>/<program>/``; names starting with ``_`` are helpers."""
    return sorted(path for path in root.glob("*/*.py") if not path.name.startswith("_"))


def _declared(path: Path, root: Path) -> tuple[str, list[Template]]:
    module = load(path)
    skill, templates = getattr(module, "SKILL", None), getattr(module, "TEMPLATES", None)
    if not isinstance(skill, str) or not templates:
        raise ValueError(
            "a template module defines SKILL and TEMPLATES; CHECKS of a skill without templates go "
            "in a module whose name starts with _, such as sat_math/_m_pda_06.py"
        )
    prefix = PREFIXES.get(path.parent.name)
    if prefix is None or not skill.startswith(prefix):
        raise ValueError(f"{path.parent.name}/ does not hold templates for {skill!r}")
    if root.resolve() == TEMPLATE_ROOT.resolve():
        known = json.loads((ROOT / "trainer/skills.json").read_text(encoding="utf-8"))["skills"]
        if skill not in {row["id"] for row in known}:
            raise ValueError(f"unknown skill {skill!r}")
    for template in templates:
        if not re.fullmatch(r"t[1-9]\d?", template.key):
            raise ValueError(f"template key {template.key!r} is not t1 to t99")
        if not isinstance(template.version, int) or template.version < 1:
            raise ValueError(f"{template.key}: version is a positive integer")
        if template.seed_version not in (None, *range(1, template.version)):
            raise ValueError(f"{template.key}: seed_version is an earlier version")
        if not template.levels or set(template.levels) - set(LEVELS):
            raise ValueError(f"{template.key}: levels are among {tuple(LEVELS)}")
        per_level = isinstance(template.count, dict)
        counts = template.count.values() if per_level else [template.count]
        if (per_level and set(template.count) != set(template.levels)) or not all(
            isinstance(n, int) and 1 <= n <= COUNT for n in counts
        ):
            raise ValueError(f"{template.key}: count is 1 to {COUNT}, for every level")
        if isinstance(template.est_seconds, dict) and set(template.est_seconds) != set(
            template.levels
        ):
            raise ValueError(f"{template.key}: est_seconds is one number, or one for every level")
    return skill, list(templates)


# -- one variant -------------------------------------------------------------------


class _Wrong(Exception):
    """A check that did not pass."""


def _answer_record(answer, rng: Random) -> dict:
    if isinstance(answer, Choices):
        options = list(answer.options)
        if len(options) != 4 or sum(option.correct for option in options) != 1:
            raise _Wrong("a choice has four options and one correct one")
        if answer.order == "shuffle":
            rng.shuffle(options)
        records = []
        for identifier, option in zip(_OPTION_IDS, options):
            record = {
                "id": identifier,
                "correct": option.correct,
                "content": as_blocks(option.content),
                "feedback": option.feedback,
            }
            if option.trap:
                record["trap"] = option.trap
            records.append(record)
        return {"kind": "choice", "order": answer.order, "options": records}
    near = []
    for row in answer.near:
        near.append({"value": row.value, "feedback": row.feedback})
        if row.trap:
            near[-1]["trap"] = row.trap
    if isinstance(answer, Numeric):
        if isinstance(answer.accept, float):
            raise _Wrong("a numeric key is an integer, a Fraction or a decimal string")
        return {
            "kind": "numeric",
            "accept": [str(answer.accept)],
            "tolerance": answer.tolerance,
            "entry": answer.entry,
            "unit": answer.unit,
            "near": near,
        }
    if isinstance(answer, Short):
        return {
            "kind": "short",
            "accept": [answer.accept],
            "normalize": answer.normalize,
            "format": answer.format,
            "keyboard": answer.keyboard,
            "near": near,
        }
    raise _Wrong(f"unknown answer kind {type(answer).__name__}")


def _item(
    skill: str, path: Path, template: Template, level: str, draft: Draft, rng: Random
) -> dict:
    drill = template.drill
    return {
        "skill": skill,
        "id": "",
        "rev": template.version,
        "difficulty": level,
        "est_seconds": template.seconds(level),
        "tags": {"lo": list(template.lo), "code": template.code},
        "passage": None if draft.passage is None else as_blocks(draft.passage),
        "stem": as_blocks(draft.stem),
        "answer": _answer_record(draft.answer, rng),
        "explanation": as_blocks(draft.explanation),
        "origin": {"kind": "drill", "from": drill}
        if drill
        else {"kind": "authored", "author": template.author},
        "check": {"kind": "machine", "hook": f"{path.parent.name}.{path.stem}:{template.key}"},
    }


def printed_of(item: dict) -> Printed:
    """The learner's view of a compiled item, copied so a solver cannot alter the item."""
    seen = json.loads(
        json.dumps([item["stem"], item["passage"], item["answer"].get("options", [])])
    )
    stem, passage, options = seen
    return Printed(
        tuple(stem),
        None if passage is None else tuple(passage),
        tuple((option["id"], tuple(option["content"])) for option in options),
        item["answer"].get("format"),
    )


def _printed_key(item: dict) -> str:
    options = sorted(
        canonical_json(option["content"]).decode() for option in item["answer"].get("options", [])
    )
    return canonical_json([item["passage"], item["stem"], options]).decode()


def _option_tex(content: Sequence[Block]) -> str | None:
    """The TeX of an option that is nothing but mathematics, or None."""
    if len(content) != 1:
        return None
    block = content[0]
    if block["type"] in ("math-inline", "math-display"):
        tex = block["tex"]
    elif block["type"] == "paragraph" and isinstance(block["text"], str):
        text = block["text"].strip()
        spans = split_math(text)
        if _NUMERIC.fullmatch(text):
            tex = text
        elif isinstance(spans, list) and len(spans) == 1 and text == rf"\({spans[0][1]}\)":
            tex = spans[0][1]
        else:
            return None
    else:
        return None
    return tex


def _option_formula(content: Sequence[Block]) -> mathread.Expr | None:
    """The formula or number an option consists of, or None when it is something else."""
    tex = _option_tex(content)
    try:
        return None if tex is None else mathread.read_expr(tex)
    except mathread.ReadError:
        return None


def _option_equation(content: Sequence[Block]) -> tuple[mathread.Expr, mathread.Expr] | None:
    """The two sides of an option that is an equation, or None."""
    tex = _option_tex(content)
    try:
        return None if tex is None else mathread.read_equation(tex)
    except mathread.ReadError:
        return None


def _infinity(content: Sequence[Block]) -> int:
    """1 or -1 for an option that is an infinity, else 0. Infinity is not a number, so such an
    option is told apart from the others by its sign alone."""
    tex = _option_tex(content)
    return 0 if tex is None else mathread.infinity(tex)


def _infinite(answer) -> bool:
    return isinstance(answer, mpmath.mpf) and mpmath.isinf(answer)


def _points(names: list[str]):
    """Probe values for the variables, and whether each variable has been negative by now."""
    negative: set[str] = set()
    for k in range(len(_PROBES) if names else 1):
        values = {name: _PROBES[(k + 7 * n) % len(_PROBES)] for n, name in enumerate(names)}
        negative.update(name for name in names if values[name] < 0)
        yield values, len(negative) == len(names)


def _same_value(first: mathread.Expr, second: mathread.Expr) -> bool:
    """Whether two formulas agree wherever both are defined. Doubt and no common ground raise."""
    names = sorted({*first.variables, *second.variables})
    needed = 2 if names else 1
    common, agreed, doubt = 0, 0, None
    for values, signed in _points(names):
        try:
            one = first(**{name: values[name] for name in first.variables})
            two = second(**{name: values[name] for name in second.variables})
        except mathread.ReadError:
            continue  # outside one of the domains
        try:
            if not mathread.close(one, two):
                return False
            agreed += 1
        except mathread.ReadError as error:
            doubt = error  # a clear difference elsewhere still settles it
        common += 1
        if signed and agreed >= _AGREEING:
            break
    if doubt:
        raise doubt
    if common < needed:
        raise _Wrong(
            f"cannot compare {first.tex!r} with {second.tex!r}: no {needed} points found where "
            "both are defined"
        )
    return True


def _same_equation(first: tuple, second: tuple) -> bool:
    """Whether left minus right of one equation is a fixed multiple of the other's."""
    sides = (*first, *second)
    names = sorted({name for side in sides for name in side.variables})
    ratio, agreed = None, 0
    for values, signed in _points(names):
        try:
            a, b, c, d = (side(**{name: values[name] for name in side.variables}) for side in sides)
            holds = mathread.close(a, b), mathread.close(c, d)
            if all(holds):
                continue  # both balance here, so there is no ratio to take
            if any(holds):
                return False
            here = (a - b) / (c - d)
            if ratio is not None and not mathread.close(here, ratio):
                return False
        except mathread.ReadError:
            continue
        ratio, agreed = here, agreed + 1
        if signed and agreed >= _AGREEING:
            break
    return agreed >= 2


def _product(expression: str) -> str:
    """The number a match of ``_ARITHMETIC`` comes to. A bare number stays as written, since its
    leading zeros may matter, and so does a power too large to work out."""
    if not re.search(rf",|\^|{_TIMES}", expression):
        return expression
    total = 1
    for factor in re.split(_TIMES, expression):
        base, _, exponent = factor.partition("^")
        base = int(base.replace(",", "").strip())
        exponent = int(exponent.strip(" {}").replace(",", "") or 1)
        if base.bit_length() * exponent > 10_000:
            return expression
        total *= base**exponent
    return str(total)


def _by_value(content: Sequence[Block] | str) -> str:
    """The words of an option with its simple arithmetic worked out, so that ``2^10``,
    ``2 × 2^9`` and ``1,024`` read the same."""
    text = content if isinstance(content, str) else plain_text(content)
    return _ARITHMETIC.sub(lambda found: _product(found[0]), text)


def _in_words(content: Sequence[Block]) -> bool:
    """Whether an option is neither a number, a formula, an equation nor plain arithmetic."""
    return (
        not _infinity(content)
        and _option_formula(content) is None
        and _option_equation(content) is None
        and not _by_value(content).isdigit()
    )


def _check_distinct(options: list[dict]) -> None:
    """No two options may read the same, or be the same number or formula."""
    contents = [canonical_json(option["content"]) for option in options]
    if len(set(contents)) != len(contents):
        raise _Wrong("two options are the same")
    if len({_by_value(option["content"]) for option in options}) != len(options):
        raise _Wrong("two options have the same value")
    signs = [_infinity(option["content"]) for option in options]
    if signs.count(1) > 1 or signs.count(-1) > 1:
        raise _Wrong("two options are the same infinity")
    formulas_read = [
        None if sign else _option_formula(option["content"]) for sign, option in zip(signs, options)
    ]
    for i, first in enumerate(formulas_read):
        for second in formulas_read[i + 1 :]:
            if first is not None and second is not None and _same_value(first, second):
                raise _Wrong("two options have the same value")
    equations = [_option_equation(option["content"]) for option in options]
    for i, first in enumerate(equations):
        for second in equations[i + 1 :]:
            if first is not None and second is not None and _same_equation(first, second):
                raise _Wrong("two options are the same equation")


def _matches(content: Sequence[Block], answer) -> bool:
    """Whether an option says what the solver computed."""
    if isinstance(answer, str):
        return _by_value(content) == _by_value(answer)
    if (sign := _infinity(content)) or _infinite(answer):
        return bool(sign) and _infinite(answer) and (answer > 0) == (sign > 0)
    formula = _option_formula(content)
    if formula is None or formula.variables:
        raise _Wrong(f"cannot read the option {plain_text(content)!r} as a number")
    if isinstance(answer, mpmath.mpf):
        return mathread.close(formula(), answer)
    try:
        return formula.exact() == answer
    except mathread.ReadError:
        # An irrational option cannot equal a fraction, but it must not be near it.
        if mathread.close(formula(), answer):
            raise _Wrong("an irrational option is too close to the exact answer") from None
        return False


def _solver_value(answer):
    if isinstance(answer, bool) or isinstance(answer, float):
        raise _Wrong(f"the solver returned {answer!r}, which is not exact")
    if isinstance(answer, int):
        return Fraction(answer)
    if isinstance(answer, (str, Fraction)):
        return answer
    if isinstance(answer, mpmath.mpf) and mpmath.isfinite(answer):
        return answer
    raise _Wrong(f"the solver returned {answer!r}")


def _chosen(options: list[dict], answer) -> dict:
    """The one option the solver's answer points to."""
    if isinstance(answer, str) and answer in _OPTION_IDS:
        found = [option for option in options if option["id"] == answer]
    else:
        found = [option for option in options if _matches(option["content"], answer)]
    if len(found) != 1:
        raise _Wrong(f"{len(found)} options match the solver's answer {answer}")
    return found[0]


def _solved(options: list[dict], answer) -> dict:
    """The one option the solver finds right: from its list of ids, or for values from the value."""
    if isinstance(answer, (list, tuple)):
        found = [option for option in options if option["id"] in answer]
        if len(answer) != 1 or len(found) != 1:
            raise _Wrong(f"the solver finds {len(answer)} options right: {list(answer)}")
        return found[0]
    if any(_in_words(option["content"]) for option in options):
        raise _Wrong(
            "the options are words, so the solver judges each and returns the list of ids it "
            "finds right"
        )
    # A limit may be infinite; a typed answer may not, so only a choice takes it.
    return _chosen(options, answer if _infinite(answer) else _solver_value(answer))


def _check_choice(item: dict, solve: Callable) -> None:
    options = item["answer"]["options"]
    _check_distinct(options)
    chosen = _solved(options, solve(printed_of(item)))
    # A solver that takes the first option that fits, as an id or as its value, ends up
    # elsewhere when the options are reversed.
    reordered = [
        dict(option, id=identifier) for identifier, option in zip(_OPTION_IDS, reversed(options))
    ]
    flipped = dict(item, answer=dict(item["answer"], options=reordered))
    again = _solved(reordered, solve(printed_of(flipped)))
    if again["content"] != chosen["content"]:
        raise _Wrong("more than one option satisfies the solver")
    if not chosen["correct"]:
        raise _Wrong(f"the solver chose {plain_text(chosen['content'])!r}, which is not the key")


def _check_numeric(item: dict, solve: Callable) -> None:
    record = item["answer"]
    answer = _solver_value(solve(printed_of(item)))
    if isinstance(answer, str):
        raise _Wrong("the solver of a numeric question returns a Fraction or an mpf")
    keys = [Fraction(value) for value in record["accept"]]
    near = [Fraction(row["value"]) for row in record["near"]]
    if len(set(near)) != len(near):
        raise _Wrong("two near values are the same")
    tolerance = None if record["tolerance"] is None else Fraction(record["tolerance"])
    for key in keys:
        if tolerance is None:
            agrees = answer == key if isinstance(answer, Fraction) else mathread.close(answer, key)
        else:
            # Within half the tolerance: nearer the edge the key is not to be trusted.
            agrees = abs(answer - mathread._mpf(key)) <= mathread._mpf(tolerance / 2)
        if not agrees:
            raise _Wrong(f"the solver got {answer}, the key is {key}")
    for value in near:
        if tolerance is None:
            # True for the answer itself and for anything too near to be told from it.
            if mathread.close(value, answer):
                raise _Wrong(f"the near value {value} is the answer")
        elif abs(mathread._mpf(value) - answer) <= mathread._mpf(10 * tolerance):
            raise _Wrong(f"the near value {value} is within ten tolerances of the answer")
    if record["entry"] == "sat" and any(abs(key) >= 100_000 for key in keys):
        raise _Wrong("the answer is too long for SAT entry")


def _normalized(text: str, mode: str) -> str:
    if mode == "case":
        return text.casefold()
    if mode == "space":
        return " ".join(text.split())
    return text


def _check_short(item: dict, solve: Callable) -> None:
    record = item["answer"]
    answer = _solver_value(solve(printed_of(item)))
    if not isinstance(answer, str):
        raise _Wrong("the solver of a short question returns the exact string")
    mode = record["normalize"]
    for key in record["accept"]:
        if _normalized(key, mode) != _normalized(answer, mode):
            raise _Wrong(f"the solver got {answer!r}, the key is {key!r}")
    near = [_normalized(row["value"], mode) for row in record["near"]]
    if len(set(near)) != len(near) or _normalized(answer, mode) in near:
        raise _Wrong("near values must differ from each other and from the answer")


def _check_text(item: dict) -> None:
    """Every formula is inside the closed TeX subset and tidily printed."""
    answer = item["answer"]
    options = answer.get("options", [])
    asked = [item["stem"], item["passage"] or [], *(option["content"] for option in options)]
    # (formula, whether it is working shown to the learner)
    texts = [(tex, False) for blocks in asked for tex in formulas(blocks)]
    if answer["kind"] == "numeric":
        texts += [(value, False) for value in answer["accept"]]
    texts += [(tex, True) for tex in formulas(item["explanation"])]
    for row in (*options, *answer.get("near", [])):
        texts += [(tex, True) for tex in _spans(row["feedback"])]
    for tex, working in texts:
        problem = check_tex(tex)
        if problem:
            raise _Wrong(f"outside the TeX subset: {problem.detail} in {tex!r}")
        untidy = mathwrite.faults(tex, working)
        if untidy:
            raise _Wrong(f"untidy maths ({', '.join(untidy)}) in {tex!r}")


def _verify(item: dict, solve: Callable) -> None:
    errors = schema_errors("trainer-pack", {"format": 1, "id": "v", "items": [item], "sheets": []})
    if errors:
        raise _Wrong("; ".join(f"{path}: {message}" for path, message in errors[:3]))
    _check_text(item)
    checks = {"choice": _check_choice, "numeric": _check_numeric, "short": _check_short}
    mathread.forget()
    checks[item["answer"]["kind"]](item, solve)


def _describe(error: Exception) -> str:
    if isinstance(error, _Wrong):
        return str(error)
    return f"{type(error).__name__}: {error}"


def _run_template(path: Path, skill: str, key: str) -> tuple[list[dict], list[Failure]]:
    """Every level and variant of one template. Levels share the record of printed questions."""
    drawing = next(t for t in load(path).TEMPLATES if t.key == key)
    solving = next(t for t in load(path).TEMPLATES if t.key == key)
    items: list[dict] = []
    failures: list[Failure] = []
    printed: set[str] = set()
    asked: set[str] = set()
    stems: set[bytes] = set()
    for level in drawing.levels:
        wanted = drawing.wanted(level)
        for number in range(1, wanted + 1):
            seed = drawing.seed_version or drawing.version
            rng = Random(f"{skill}/{key}{level}/{seed}/{number}")
            try:
                for _ in range(ATTEMPTS):
                    try:
                        draft = _fixed(drawing.draw, rng, level)
                    except Reject:
                        continue
                    item = _fixed(_item, skill, path, drawing, level, draft, rng)
                    text = _printed_key(item)
                    stem = canonical_json([level, item["passage"], item["stem"]])
                    # Without an identity, other wrong options do not make another question.
                    seen = stem in stems if draft.identity is None else draft.identity in asked
                    if text in printed or seen:
                        continue
                    printed.add(text)
                    stems.add(stem)
                    if draft.identity is not None:
                        asked.add(draft.identity)
                    break
                else:
                    failures.append(
                        Failure(
                            skill,
                            key,
                            level,
                            number,
                            f"cannot fill {wanted} variants: {ATTEMPTS} draws in a row were "
                            "rejected or repeated an earlier question",
                        )
                    )
                    break
                item["id"] = f"{skill}-{key}{LEVELS[level]}-{number:03d}"
                _fixed(_verify, item, partial(_fixed, solving.solve))
            except Exception as error:  # every failure is reported, with its variant
                failures.append(Failure(skill, key, level, number, _describe(error)))
                continue
            items.append(item)
    return items, failures


def _unit(args: tuple) -> tuple[list[dict], list[Failure]]:
    path, skill, key, stored, begun = args
    try:
        with _watching() as opened:
            items, failures = _run_template(path, skill, key)
        failures += [
            Failure(skill, key, "", None, f"reads {name}, which the name of its proof leaves out")
            for name in _unnamed(path, opened)
        ]
    except Exception as error:
        return [], [Failure(skill, key, "", None, _describe(error))]
    if stored is not None and not failures and not _edited(path, begun):
        _keep(stored, items)
    return items, failures


# -- the whole build -----------------------------------------------------------


@contextmanager
def _filling(cache: Path | None) -> Iterator[Callable | None]:
    """One process at a time fills a cache. Those that wait then read what it made: several gates
    load the bank at once. Yields what a worker calls first: it inherits the lock, and would hold
    it for ever if this process were killed."""
    if cache is None:
        yield None
        return
    cache = Path(cache)
    cache.parent.mkdir(parents=True, exist_ok=True)
    with cache.with_name(cache.name + ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"Waiting for the build that holds {lock.name}", file=sys.stderr, flush=True)
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield lock.close


def _skill_named(path: Path) -> str | None:
    """The ``SKILL`` a module that cannot be loaded names in its source, if it can be seen."""
    found = re.search(rb"""^SKILL = ["']([a-z0-9-]+)["']""", path.read_bytes(), re.MULTILINE)
    return found[1].decode() if found else None


def build(
    skill: str | Collection[str] | None = None,
    *,
    root: Path = TEMPLATE_ROOT,
    processes: int | None = None,
    cache: Path | None = CACHE_DIR,
) -> Build:
    """Generate and prove the variants of one skill, of several, or of all of them.

    The result does not depend on ``processes``. ``cache=None`` regenerates everything.
    A module that cannot be loaded is a failure unless it names a skill that was not asked for.
    """
    result = Build()
    wanted = {skill} if isinstance(skill, str) else skill
    units = []
    keys: set[tuple[str, str]] = set()
    begun = time.time_ns()
    drawings = {} if cache is None else {name: _drawings_digest(name) for name in PREFIXES}
    for path in discover(root):
        try:
            owner, templates = _declared(path, root)
        except Exception as error:
            if wanted is None or _skill_named(path) in (None, *wanted):
                result.failures.append(
                    Failure(f"{path.parent.name}/{path.name}", "", "", None, _describe(error))
                )
            continue
        for template in templates:
            if (owner, template.key) in keys:
                result.failures.append(Failure(owner, template.key, "", None, "key used twice"))
                continue
            keys.add((owner, template.key))
            result.authors.setdefault(owner, {})[template.key] = template.author
            if wanted is None or owner in wanted:
                stored = None
                if cache is not None:
                    name = _cache_key(path, template.key, drawings[path.parent.name])
                    stored = Path(cache) / f"{name}.proof"
                units.append((path, owner, template.key, stored, begun))
    # Only what has to be generated is worth a process: reading a proved template is not.
    kept = {unit: _read(unit[3]) for unit in units}
    made = {unit: (items, []) for unit, items in kept.items() if items is not None}
    if len(made) < len(units):
        with _filling(cache) as release:
            # Another process may have proved some while this one waited.
            late = {unit: _read(unit[3]) for unit in units if unit not in made}
            made.update((unit, (items, [])) for unit, items in late.items() if items is not None)
            fresh = [unit for unit in units if unit not in made]
            workers = min(processes or min(8, os.cpu_count() or 1), len(fresh))
            if workers > 1:
                with ProcessPoolExecutor(workers, initializer=release) as pool:
                    made.update(zip(fresh, pool.map(_unit, fresh)))
            else:
                made.update((unit, _unit(unit)) for unit in fresh)
    outputs = [made[unit] for unit in units]
    asked: dict[tuple[str, str], str] = {}
    for (path, owner, key, *_), (items, failures) in zip(units, outputs):
        result.variants.setdefault(owner, []).extend(items)
        result.failures.extend(failures)
        for item in items:
            first = asked.setdefault((owner, _printed_key(item)), item["id"])
            if first != item["id"]:
                number = int(item["id"][-3:])
                result.failures.append(
                    Failure(owner, key, item["difficulty"], number, f"repeats {first}")
                )
    return result
