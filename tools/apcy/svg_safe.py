"""The compile-time check of a v2 figure's SVG file (ADR 0008 section 2).

A figure block names `figures/<name>.svg` beside `plan.json` and the SHA-256 of its raw bytes.
`read_figure` opens the file without following any symbolic link, refuses anything but a regular
file of at most 256 KiB, and returns its bytes. `check_svg` then judges those bytes as a closed,
grayscale, offline drawing: no DTD, entity, comment, CDATA section or processing instruction; one
`svg` root in the SVG namespace and no other namespace; only the listed elements and attributes,
each value checked; `url(#id)` only in paint and clipping, naming a pattern or clip path of the
same file; and paint that is `none`, a gray or a local pattern. Compile never repairs or
reserializes a file: the bytes it checked are the bytes it packages and prints.
"""

from __future__ import annotations

import errno
import math
import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path
from xml.parsers import expat

MAX_BYTES = 256 * 1024
MAX_SIDE = 4096
SVG_NS = "http://www.w3.org/2000/svg"
SRC = re.compile(r"figures/[a-z0-9][a-z0-9._-]*\.svg")

ELEMENTS = frozenset(
    "svg g defs title desc rect circle ellipse line polyline polygon path text tspan "
    "clipPath pattern".split()
)
TEXT_ELEMENTS = frozenset({"text", "tspan", "title", "desc"})

_NUMBER = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
NUMBER = re.compile(_NUMBER)
NUMBER_LIST = re.compile(rf"\s*(?:{_NUMBER})(?:(?:\s*,\s*|\s+)(?:{_NUMBER}))*\s*")
# Path data (SVG 1.1 section 8.3.9): each command letter and the count of numbers one set of its
# arguments takes. A command repeats while further full sets follow; an arc's two flags are 0 or 1.
PATH_ARITY = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}
NUMBER_AT = re.compile(_NUMBER)
WHITE = re.compile(r"[ \t\r\n]*")
COMMA_WSP = re.compile(r"[ \t\r\n]*(,)?[ \t\r\n]*")
# A transform list (SVG 1.1 section 7.6): each function and the argument counts it takes.
TRANSFORM_FUNCTION = re.compile(
    rf"[ \t\r\n]*(matrix|translate|scale|rotate|skewX|skewY)[ \t\r\n]*\("
    rf"[ \t\r\n]*({_NUMBER}(?:(?:[ \t\r\n]*,[ \t\r\n]*|[ \t\r\n]+){_NUMBER})*)[ \t\r\n]*\)"
)
TRANSFORM_ARITY = {
    "matrix": {6}, "translate": {1, 2}, "scale": {1, 2}, "rotate": {1, 3},
    "skewX": {1}, "skewY": {1},
}
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
CLASS = re.compile(r"[A-Za-z0-9_-]+(?: [A-Za-z0-9_-]+)*")
DATA_NAME = re.compile(r"data-[a-z][a-z0-9-]{0,40}")
# A data-* value is a token: no white space, quotes, markup, colon or hash, so it can never be read
# as a URL or a reference. The pilot figures write expressions such as -x*(x-3)*(x-5)^2/24, and an
# empty one for a curve drawn through its points alone.
DATA_VALUE = re.compile(r"[A-Za-z0-9._+\-*/^()]{0,200}")
LOCAL_URL = re.compile(r"url\(#([A-Za-z][A-Za-z0-9_-]{0,63})\)")
GRAY = re.compile(r"#(?:([0-9a-fA-F])\1\1|([0-9a-fA-F]{2})\2\2)")

COORDINATES = frozenset({"x", "y", "dx", "dy"})
POSITIONS = frozenset({"cx", "cy", "x1", "y1", "x2", "y2"})
# A size below zero is an error in SVG, not an empty shape: it is refused.
SIZES = frozenset({"width", "height", "rx", "ry", "r"})
ENUMS = {
    "fill-rule": {"nonzero", "evenodd"},
    "clip-rule": {"nonzero", "evenodd"},
    "stroke-linecap": {"butt", "round", "square"},
    "stroke-linejoin": {"miter", "round", "bevel"},
    "font-family": {"sans-serif", "serif", "monospace"},
    "font-style": {"normal", "italic", "oblique"},
    "font-weight": {"normal", "bold", "bolder", "lighter", *map(str, range(100, 1000, 100))},
    "text-anchor": {"start", "middle", "end"},
    "dominant-baseline": {"auto", "middle", "central", "hanging", "alphabetic", "mathematical"},
    "patternUnits": {"userSpaceOnUse", "objectBoundingBox"},
    "patternContentUnits": {"userSpaceOnUse", "objectBoundingBox"},
    "clipPathUnits": {"userSpaceOnUse", "objectBoundingBox"},
    "role": {"img"},
}
NON_NEGATIVE = frozenset({"stroke-width", "stroke-miterlimit", "font-size"})
OPACITY = frozenset({"opacity", "fill-opacity", "stroke-opacity"})
ATTRIBUTES = frozenset(
    {
        *COORDINATES, *POSITIONS, *SIZES, *ENUMS, *NON_NEGATIVE, *OPACITY,
        "points", "d", "transform", "patternTransform", "fill", "stroke", "clip-path",
        "stroke-dasharray", "stroke-dashoffset", "id", "class", "viewBox",
    }
)


class FigureProblem(ValueError):
    """A figure file that cannot be packaged: `code` is `figure.missing`, `.unsafe` or `.size`."""

    def __init__(self, code: str, detail: str):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class Drawing:
    """What print needs of a checked drawing: its size in SVG user units."""

    width: float
    height: float


def read_figure(root: Path, src: str) -> bytes:
    """The raw bytes of `root/src`.

    It must be a regular file, reached with no symbolic link, of at most 256 KiB.
    """
    if not SRC.fullmatch(src):
        raise FigureProblem("figure.unsafe", f"{src!r} is not figures/<name>.svg")
    folder, name = src.split("/")
    try:
        base = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    except OSError as error:
        raise FigureProblem("figure.missing", f"cannot open the plan directory: {error.strerror}")
    try:
        try:
            directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=base)
        except OSError as error:
            raise _open_problem(folder, error) from None
        try:
            try:
                fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            except OSError as error:
                raise _open_problem(src, error) from None
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                os.close(fd)
                raise FigureProblem("figure.unsafe", f"{src} is not a regular file")
            with os.fdopen(fd, "rb") as file:
                data = file.read(MAX_BYTES + 1)
        finally:
            os.close(directory)
    finally:
        os.close(base)
    if len(data) > MAX_BYTES:
        raise FigureProblem("figure.size", f"{src} is larger than {MAX_BYTES} bytes")
    return data


def _open_problem(path: str, error: OSError) -> FigureProblem:
    if error.errno == errno.ENOENT:
        return FigureProblem("figure.missing", f"{path} does not exist")
    if error.errno in (errno.ELOOP, errno.EMLINK):
        return FigureProblem("figure.unsafe", f"{path} is a symbolic link")
    if error.errno == errno.ENOTDIR:
        return FigureProblem("figure.unsafe", f"{path} is not a directory")
    return FigureProblem("figure.missing", f"cannot open {path}: {error.strerror}")


def _unsafe(detail: str) -> FigureProblem:
    return FigureProblem("figure.unsafe", detail)


def _number(value: str, name: str) -> float:
    if not NUMBER.fullmatch(value):
        raise _unsafe(f"{name}={value!r} is not a plain number")
    number = float(value)
    if not math.isfinite(number):
        raise _unsafe(f"{name}={value!r} is not finite")
    return number


def _check_value(element: str, name: str, value: str, references: list[tuple[str, str]]) -> None:
    where = f"<{element} {name}>"
    if name in COORDINATES or name == "points":
        if not NUMBER_LIST.fullmatch(value):
            raise _unsafe(f"{where}={value!r} is not a list of numbers")
        tokens = re.split(r"[\s,]+", value.strip())
        for token in tokens:
            _number(token, name)
        if name == "points" and len(tokens) % 2:
            raise _unsafe(f"{where} has an odd count of numbers, not x,y pairs")
    elif name in POSITIONS or name == "stroke-dashoffset":
        _number(value, f"{where}")
    elif name in SIZES or name in NON_NEGATIVE:
        if _number(value, where) < 0:
            raise _unsafe(f"{where}={value!r} is negative")
    elif name in OPACITY:
        if not 0 <= _number(value, where) <= 1:
            raise _unsafe(f"{where}={value!r} is not between 0 and 1")
    elif name in ENUMS:
        if value not in ENUMS[name]:
            raise _unsafe(f"{where}={value!r} is not one of {', '.join(sorted(ENUMS[name]))}")
    elif name == "d":
        problem = _path_problem(value)
        if problem is not None:
            raise _unsafe(f"{where} {problem}")
    elif name in ("transform", "patternTransform"):
        problem = _transform_problem(value)
        if problem is not None:
            raise _unsafe(f"{where}={value!r} {problem}")
    elif name == "stroke-dasharray":
        if value != "none":
            if not NUMBER_LIST.fullmatch(value):
                raise _unsafe(f"{where}={value!r} is not a dash list")
            if any(_number(token, where) < 0 for token in re.split(r"[\s,]+", value.strip())):
                raise _unsafe(f"{where}={value!r} has a negative dash")
    elif name in ("fill", "stroke"):
        local = LOCAL_URL.fullmatch(value)
        if local:
            references.append((local.group(1), "pattern"))
        elif value != "none" and not GRAY.fullmatch(value.lower()):
            raise _unsafe(f"{where}={value!r}: paint is none, a gray #rgb or #rrggbb, or url(#id)")
    elif name == "clip-path":
        local = LOCAL_URL.fullmatch(value)
        if local:
            references.append((local.group(1), "clipPath"))
        elif value != "none":
            raise _unsafe(f"{where}={value!r}: clipping is none or url(#id)")
    elif name == "id":
        if not ID.fullmatch(value):
            raise _unsafe(f"{where}={value!r} is not a simple identifier")
    elif name == "class":
        if not CLASS.fullmatch(value):
            raise _unsafe(f"{where}={value!r} is not a list of class names")
    elif name == "viewBox":
        raise _unsafe(f"{where}: only the root carries a viewBox")
    else:  # pragma: no cover - every listed attribute has a rule above
        raise _unsafe(f"{where} has no value rule")


def _path_problem(d: str) -> str | None:
    """Why `d` is not path data, or None. Empty data draws nothing and is allowed."""
    at = WHITE.match(d).end()
    if at < len(d) and d[at] not in "Mm":
        return "does not start with a moveto"
    while at < len(d):
        command = d[at]
        if command.lower() not in PATH_ARITY:
            return f"has {command!r} where a command letter belongs"
        arity = PATH_ARITY[command.lower()]
        at = WHITE.match(d, at + 1).end()
        if arity == 0:
            continue
        sets = 0
        while at < len(d) and d[at].lower() not in PATH_ARITY:
            for index in range(arity):
                if index:
                    at = COMMA_WSP.match(d, at).end()
                if command in "Aa" and index in (3, 4):
                    if at < len(d) and d[at] in "01":
                        at += 1
                        continue
                    return f"gives {command} an arc flag that is not 0 or 1"
                number = NUMBER_AT.match(d, at)
                if number is None:
                    return f"gives {command} an incomplete or malformed set of {arity} numbers"
                value = float(number.group())
                if not math.isfinite(value):
                    return f"gives {command} a number that is not finite"
                if command in "Aa" and index in (0, 1) and value < 0:
                    return f"gives {command} a negative radius"
                at = number.end()
            sets += 1
            separator = COMMA_WSP.match(d, at)
            at = separator.end()
            if separator.group(1) and (at == len(d) or d[at].lower() in PATH_ARITY):
                return f"has a comma after {command}'s last numbers"
        if sets == 0:
            return f"gives {command} no numbers"
    return None


def _transform_problem(value: str) -> str | None:
    """Why `value` is not a transform list with each function's own count of arguments, or None."""
    at = 0
    while True:
        function = TRANSFORM_FUNCTION.match(value, at)
        if function is None:
            return "is not a list of transform functions"
        name, arguments = function.groups()
        numbers = re.split(r"[ \t\r\n]*,[ \t\r\n]*|[ \t\r\n]+", arguments)
        if len(numbers) not in TRANSFORM_ARITY[name]:
            counts = " or ".join(map(str, sorted(TRANSFORM_ARITY[name])))
            return f"gives {name} {len(numbers)} arguments, not {counts}"
        for number in numbers:
            if not math.isfinite(float(number)):
                return f"gives {name} a number that is not finite"
        at = function.end()
        if not value[at:].strip(" \t\r\n"):
            return None
        at = COMMA_WSP.match(value, at).end()


def check_svg(data: bytes, src: str = "figure") -> Drawing:
    """Judge the bytes of one figure file. Raises FigureProblem; returns the drawing's size."""
    if b"<!" in data or b"<?" in data:
        raise _unsafe(
            f"{src} holds a DOCTYPE, entity, comment, CDATA section or processing instruction"
        )
    try:
        data.decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        raise _unsafe(f"{src} is not UTF-8 at byte {error.start}") from None

    parser = expat.ParserCreate(encoding="UTF-8", namespace_separator=" ")
    parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    stack: list[str] = []
    ids: dict[str, str] = {}
    references: list[tuple[str, str]] = []
    size: list[float] = []

    def refuse(what: str):
        def handler(*_: object) -> None:
            raise _unsafe(f"{src} holds {what}")

        return handler

    for handler, what in (
        ("StartDoctypeDeclHandler", "a DOCTYPE"),
        ("EntityDeclHandler", "an entity declaration"),
        ("UnparsedEntityDeclHandler", "an entity declaration"),
        ("NotationDeclHandler", "a notation declaration"),
        ("ElementDeclHandler", "an element declaration"),
        ("AttlistDeclHandler", "an attribute declaration"),
        ("ProcessingInstructionHandler", "a processing instruction"),
        ("CommentHandler", "a comment"),
        ("StartCdataSectionHandler", "a CDATA section"),
        ("ExternalEntityRefHandler", "an external entity"),
        ("SkippedEntityHandler", "an entity reference"),
        ("XmlDeclHandler", "an XML declaration"),
    ):
        setattr(parser, handler, refuse(what))

    def namespace(prefix: str | None, uri: str) -> None:
        if prefix is not None or uri != SVG_NS:
            raise _unsafe(f"{src} declares the foreign namespace {uri!r}")

    def start(tag: str, attributes: dict[str, str]) -> None:
        uri, _, local = tag.rpartition(" ")
        if uri != SVG_NS:
            raise _unsafe(f"<{local}> is not in the SVG namespace")
        if local not in ELEMENTS:
            raise _unsafe(f"<{local}> is not an allowed element")
        if local == "svg" and stack:
            raise _unsafe("a nested <svg> is not allowed")
        if not stack and local != "svg":
            raise _unsafe(f"the root is <{local}>, not <svg>")
        for name, value in attributes.items():
            if " " in name:
                raise _unsafe(f"<{local}> has the namespaced attribute {name.split(' ')[-1]!r}")
            if DATA_NAME.fullmatch(name):
                if not DATA_VALUE.fullmatch(value) or "url(" in value.lower():
                    raise _unsafe(f"<{local} {name}>={value!r} is not a token")
                continue
            if name not in ATTRIBUTES or (name == "role" and stack):
                raise _unsafe(f"<{local}> has the attribute {name!r}, which is not allowed")
            if not stack and name in ("width", "height", "viewBox"):
                continue
            _check_value(local, name, value, references)
            if name == "id":
                if value in ids:
                    raise _unsafe(f"the id {value!r} is used twice")
                ids[value] = local
        if not stack:
            size.extend(_root_size(attributes))
        stack.append(local)

    def end(_: str) -> None:
        stack.pop()

    def characters(text: str) -> None:
        if stack and stack[-1] not in TEXT_ELEMENTS and text.strip():
            raise _unsafe(f"<{stack[-1]}> holds text")

    parser.StartNamespaceDeclHandler = namespace
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = characters
    try:
        parser.Parse(data, True)
    except expat.ExpatError as error:
        reason = expat.errors.messages[error.code]
        raise _unsafe(f"{src} is not well-formed XML: {reason}") from None
    for target, kind in references:
        if ids.get(target) != kind:
            raise _unsafe(f"url(#{target}) does not name a <{kind}> of this file")
    return Drawing(*size)


def _root_size(attributes: dict[str, str]) -> tuple[float, float]:
    sides = []
    for name in ("width", "height"):
        value = attributes.get(name)
        if value is None:
            raise _unsafe(f"the root has no {name}")
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value):
            raise _unsafe(f"the root {name}={value!r} is not a unitless positive number")
        number = float(value)
        if not 0 < number <= MAX_SIDE:
            raise FigureProblem("figure.size", f"the root {name} {value} is not in (0, {MAX_SIDE}]")
        sides.append(number)
    box = attributes.get("viewBox")
    if box is None:
        raise _unsafe("the root has no viewBox")
    parts = re.split(r"[\s,]+", box.strip())
    if len(parts) != 4 or [_number(part, "viewBox") for part in parts] != [0, 0, *sides]:
        raise _unsafe(f"the root viewBox={box!r} is not 0 0 width height")
    return sides[0], sides[1]
