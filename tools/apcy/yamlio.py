"""Strict YAML and JSON loading for canonical records.

Differences from plain ``yaml.safe_load``:

* a repeated mapping key is an error (PyYAML silently keeps the last one);
* only lowercase ``true`` and ``false`` are booleans, so a bare ``no`` or ``on`` stays a string;
* integers are plain decimals and there are no floats, so ``12:30``, ``0777`` and a topic code such
  as ``2.10`` stay exactly as written;
* timestamps are not parsed, they stay strings.

When PyYAML has libyaml, its much faster parser reads ordinary text. It is not the same parser as
PyYAML's own: it accepts some text that PyYAML rejects, and it words errors differently. It only
supplies events to the same composer and constructors, and only a load that succeeds is kept.
Unusual text and every failure are loaded again by PyYAML, which decides the data or diagnostic.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import pickle
import re
import stat
from enum import StrEnum
from pathlib import Path
from typing import Any

import yaml
from yaml.composer import Composer
from yaml.constructor import ConstructorError, SafeConstructor
from yaml.events import AliasEvent, CollectionStartEvent, ScalarEvent
from yaml.reader import Reader
from yaml.resolver import Resolver

_BOOL = re.compile(r"^(?:true|false)$")
_INT = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
_DROPPED_TAGS = {
    "tag:yaml.org,2002:bool",
    "tag:yaml.org,2002:int",
    "tag:yaml.org,2002:float",
    "tag:yaml.org,2002:timestamp",
}

# These limits leave ample room for authored records while bounding work caused by repeated aliases.
MAX_EXPANDED_NODES = 1_000_000
MAX_LITERAL_SCREEN_NODES = 2_000_000
MAX_ALIAS_DEPTH = 100

# Set only by the test run: a private directory that shares parsed screens between its processes.
screen_cache: Path | None = None
CACHED_SCREEN_CHARS = 1_000_000

# Text on which libyaml and PyYAML are known to disagree: tabs, the other line breaks, byte order
# marks, directives and a comment that touches a block scalar header.
_UNUSUAL_TEXT = re.compile(r"[\t\r\x85\u2028\u2029\ufeff]|^%|[|>][-+0-9]*#", re.MULTILINE)
# Deeper documents are left to PyYAML, so that its recursion limit is the only one that applies.
_MAX_C_PARSER_DEPTH = 50


class LoadErrorKind(StrEnum):
    OS = "os"
    DECODE = "decode"
    YAML = "yaml"
    JSON = "json"
    LIMIT = "limit"


class LoadError(Exception):
    """A source could not be read, decoded, or parsed."""

    def __init__(
        self, path: Path | str, message: str, line: int | None = None, *, kind: LoadErrorKind
    ) -> None:
        self.kind = kind
        self.path = str(path)
        self.line = line
        self.message = message
        where = f"{self.path}:{line}" if line else self.path
        super().__init__(f"{where}: {message}")


class DiagnosticLoader(yaml.SafeLoader):
    """SafeLoader with bounded aliases and source-aware constructor diagnostics."""

    def __init__(self, stream: Any) -> None:
        super().__init__(stream)
        self._reset_marks()

    def _reset_marks(self) -> None:
        self.alias_edges: set[tuple[int, int]] = set()
        self.outermost_mark: yaml.Mark | None = None
        self.deepest_mark: yaml.Mark | None = None

    def compose_node(self, parent: yaml.Node | None, index: Any) -> yaml.Node:
        alias = self.check_event(AliasEvent)
        mark = self.peek_event().start_mark
        if self.outermost_mark is None:
            self.outermost_mark = mark
        self.deepest_mark = mark
        try:
            node = super().compose_node(parent, index)
        except RecursionError as error:
            raise _ConstructorFailure(
                self.deepest_mark or self.outermost_mark or mark, error
            ) from error
        if alias and parent is not None:
            self.alias_edges.add((id(parent), id(node)))
        return node

    def construct_object(self, node: yaml.Node, deep: bool = False) -> Any:
        try:
            return super().construct_object(node, deep=deep)
        except RecursionError as error:
            raise _ConstructorFailure(node.start_mark, error) from error
        except yaml.YAMLError:
            raise
        except _ConstructorFailure:
            raise
        except Exception as error:
            frame = error.__traceback__
            while frame is not None and frame.tb_next is not None:
                frame = frame.tb_next
            if frame is not None and frame.tb_frame.f_code.co_filename == __file__:
                raise
            raise _ConstructorFailure(node.start_mark, error) from error

    def get_single_data(self) -> Any:
        node = self.get_single_node()
        if node is None:
            return None
        limit = self.expansion_limit if not self.alias_edges else MAX_EXPANDED_NODES
        _check_expansion_limits(node, self.alias_edges, limit)
        return self.construct_document(node)

    expansion_limit = MAX_EXPANDED_NODES


class StrictLoader(DiagnosticLoader):
    """Strict loader with duplicate-key detection and conservative scalar typing."""


class ScreenLoader(StrictLoader):
    """Strict literal screen loader with a larger cap when no aliases are present."""

    expansion_limit = MAX_LITERAL_SCREEN_NODES


class _ConstructorFailure(Exception):
    def __init__(self, mark: yaml.Mark, error: Exception) -> None:
        self.mark = mark
        self.error = error
        super().__init__(str(error))


def _check_expansion_limits(
    root: yaml.Node, alias_edges: set[tuple[int, int]], max_nodes: int = MAX_EXPANDED_NODES
) -> None:
    """Bound the fully expanded node walk before constructors allocate objects."""
    active: set[int] = set()
    stack: list[tuple[yaml.Node, int, bool, int | None]] = [(root, 0, False, None)]
    expanded = 0
    while stack:
        node, alias_depth, leaving, parent_id = stack.pop()
        identity = id(node)
        if leaving:
            active.remove(identity)
            continue
        if identity in active:
            _expansion_error(node, f"alias depth exceeds {MAX_ALIAS_DEPTH}")
        alias_depth += int(parent_id is not None and (parent_id, identity) in alias_edges)
        if alias_depth > MAX_ALIAS_DEPTH:
            _expansion_error(node, f"alias depth exceeds {MAX_ALIAS_DEPTH}")
        expanded += 1
        if expanded > max_nodes:
            _expansion_error(node, f"expanded node count exceeds {max_nodes}")
        active.add(identity)
        stack.append((node, alias_depth, True, None))
        children = node.value if isinstance(node, yaml.SequenceNode) else (
            [child for pair in node.value for child in pair]
            if isinstance(node, yaml.MappingNode) else []
        )
        stack.extend((child, alias_depth, False, identity) for child in reversed(children))


class _ExpansionLimit(ConstructorError):
    pass


def _expansion_error(node: yaml.Node, message: str) -> None:
    raise _ExpansionLimit(
        "while checking YAML alias expansion", node.start_mark, message, node.start_mark
    )


def _install_resolvers() -> None:
    table: dict[str, list[tuple[str, re.Pattern[str]]]] = {}
    for first, entries in yaml.SafeLoader.yaml_implicit_resolvers.items():
        kept = [(tag, rx) for tag, rx in entries if tag not in _DROPPED_TAGS]
        if kept:
            table[first] = kept
    StrictLoader.yaml_implicit_resolvers = table
    StrictLoader.add_implicit_resolver("tag:yaml.org,2002:bool", _BOOL, list("tf"))
    StrictLoader.add_implicit_resolver("tag:yaml.org,2002:int", _INT, list("-0123456789"))


_install_resolvers()


def _construct_int(loader: StrictLoader, node: yaml.Node) -> int:
    try:
        return int(loader.construct_scalar(node))  # type: ignore[arg-type]
    except (ValueError, TypeError, OverflowError) as error:
        raise ConstructorError(
            "while constructing an integer", node.start_mark, str(error), node.start_mark
        ) from error


def _construct_bool(loader: StrictLoader, node: yaml.Node) -> bool:
    return loader.construct_scalar(node) == "true"  # type: ignore[arg-type]


def _construct_mapping(loader: StrictLoader, node: yaml.MappingNode) -> dict[Any, Any]:
    loader.flatten_mapping(node)
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        try:
            hash(key)
        except TypeError as error:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                "found an unhashable key",
                key_node.start_mark,
            ) from error
        if key in mapping:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found a repeated key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=True)
    return mapping


StrictLoader.add_constructor("tag:yaml.org,2002:int", _construct_int)
StrictLoader.add_constructor("tag:yaml.org,2002:bool", _construct_bool)
StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


class _UsePyYAML(Exception):
    """The C parser cannot be trusted to agree with PyYAML about this document."""


def _with_c_parser(base: type[DiagnosticLoader]) -> type[DiagnosticLoader]:
    """Give ``base`` the libyaml parser, keeping its composer and constructors."""
    parser = yaml.cyaml.CParser

    class CParserLoader(parser, base):
        # CParser has a composer of its own that would bypass compose_node.
        get_single_node = Composer.get_single_node

        def __init__(self, stream: str) -> None:
            parser.__init__(self, stream)
            Composer.__init__(self)
            SafeConstructor.__init__(self)
            Resolver.__init__(self)
            self._reset_marks()
            self.depth = 0
            self.flow_depth = 0

        def compose_node(self, parent: yaml.Node | None, index: Any) -> yaml.Node:
            event = self.peek_event()
            # The parsers differ on the "!" tag and on "?" in a plain scalar inside [] or {}.
            if getattr(event, "tag", None) is not None or (
                self.flow_depth
                and isinstance(event, ScalarEvent)
                and not event.style
                and "?" in event.value
            ):
                raise _UsePyYAML
            flow = isinstance(event, CollectionStartEvent) and bool(event.flow_style)
            self.depth += 1
            self.flow_depth += flow
            if self.depth > _MAX_C_PARSER_DEPTH:
                raise _UsePyYAML
            node = super().compose_node(parent, index)
            self.depth -= 1
            self.flow_depth -= flow
            return node

    return CParserLoader


_C_PARSER_LOADERS: dict[type[DiagnosticLoader], type[DiagnosticLoader]] = (
    {base: _with_c_parser(base) for base in (DiagnosticLoader, StrictLoader, ScreenLoader)}
    if yaml.__with_libyaml__
    else {}
)


def _load_with_c_parser(text: str, loader: type[DiagnosticLoader]) -> tuple[bool, Any]:
    """Return ``(True, data)``, or ``(False, None)`` when PyYAML has to decide."""
    accelerated = _C_PARSER_LOADERS.get(loader)
    if accelerated is None or _UNUSUAL_TEXT.search(text) or Reader.NON_PRINTABLE.search(text):
        return False, None
    try:
        active_loader = accelerated(text)
        try:
            return True, active_loader.get_single_data()
        finally:
            active_loader.dispose()
    except Exception:
        # PyYAML loads it again and reports any error, including a defect in this module.
        return False, None


def _load_yaml_text(
    text: str, path: Path | str, loader: type[DiagnosticLoader], line_offset: int
) -> Any:
    loaded, data = _load_with_c_parser(text, loader)
    if loaded:
        return data
    active_loader: DiagnosticLoader | None = None
    try:
        active_loader = loader(text)
        try:
            return active_loader.get_single_data()
        finally:
            active_loader.dispose()
    except _ConstructorFailure as error:
        line = line_offset + error.mark.line + 1
        kind = (
            LoadErrorKind.LIMIT if isinstance(error.error, RecursionError) else LoadErrorKind.YAML
        )
        raise LoadError(
            path, f"YAML error: cannot construct a value ({error.error})", line, kind=kind
        ) from error.error
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        position = getattr(error, "position", None)
        line = (
            line_offset + mark.line + 1
            if mark is not None
            else line_offset + text[:position].count("\n") + 1
            if isinstance(position, int)
            else None
        )
        problem = getattr(error, "problem", None) or str(error)
        kind = LoadErrorKind.LIMIT if isinstance(error, _ExpansionLimit) else LoadErrorKind.YAML
        raise LoadError(path, f"YAML error: {problem}", line, kind=kind) from error
    except RecursionError as error:
        mark = (
            active_loader.deepest_mark or active_loader.outermost_mark
            if active_loader is not None
            else None
        )
        line = line_offset + mark.line + 1 if mark is not None else line_offset + 1
        raise LoadError(
            path,
            "YAML error: nesting exceeds the loader recursion limit",
            line,
            kind=LoadErrorKind.LIMIT,
        ) from error
    except Exception as error:
        # PyYAML constructors have raised several unrelated built-in exceptions.
        # Keep errors from this module's own code visible as programming defects.
        frame = error.__traceback__
        while frame is not None and frame.tb_next is not None:
            frame = frame.tb_next
        if frame is not None and frame.tb_frame.f_code.co_filename == __file__:
            raise
        raise LoadError(
            path,
            f"YAML error: cannot construct a value ({error})",
            line_offset + 1,
            kind=LoadErrorKind.YAML,
        ) from error


def load_yaml_text(
    text: str, path: Path | str = "<string>", *, line_offset: int = 0
) -> Any:
    return _load_yaml_text(text, path, StrictLoader, line_offset)


def load_safe_yaml_text(
    text: str, path: Path | str = "<string>", *, line_offset: int = 0
) -> Any:
    """Load legacy SafeLoader data through the shared diagnostics and expansion limits."""
    return _load_yaml_text(text, path, DiagnosticLoader, line_offset)


def load_safe_yaml(path: Path) -> Any:
    return load_safe_yaml_text(_read(path), path)


def load_yaml(path: Path) -> Any:
    return load_yaml_text(_read(path), path)


def load_screen_yaml(path: Path) -> Any:
    """Load SAT screening evidence with a larger bound for literal-only documents.

    With ``screen_cache`` set, a large screen is parsed once. The entry is named by a digest of the
    text just read, so a changed file is parsed again, and each call returns its own copy.
    """
    text = _read(path)
    if screen_cache is None or len(text) < CACHED_SCREEN_CHARS:
        return _load_yaml_text(text, path, ScreenLoader, 0)
    entry = screen_cache / hashlib.sha256(text.encode()).hexdigest()
    if entry.exists():
        return pickle.loads(entry.read_bytes())
    data = _load_yaml_text(text, path, ScreenLoader, 0)
    staged = entry.with_name(f"{entry.name}.{os.getpid()}")
    staged.write_bytes(pickle.dumps(data, pickle.HIGHEST_PROTOCOL))
    os.replace(staged, entry)
    return data


def _json_pairs(path: Path | str):
    def hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise LoadError(path, f"JSON error: repeated key {key!r}", kind=LoadErrorKind.JSON)
            result[key] = value
        return result

    return hook


def _reject_constant(path: Path | str):
    def hook(name: str) -> Any:
        raise LoadError(path, f"JSON error: {name} is not allowed", kind=LoadErrorKind.JSON)

    return hook


def load_json_text(text: str, path: Path | str = "<string>") -> Any:
    try:
        return json.loads(
            text, object_pairs_hook=_json_pairs(path), parse_constant=_reject_constant(path)
        )
    except json.JSONDecodeError as error:
        raise LoadError(
            path, f"JSON error: {error.msg}", error.lineno, kind=LoadErrorKind.JSON
        ) from error


def load_json(path: Path) -> Any:
    return load_json_text(_read(path), path)


def load_any(path: Path) -> Any:
    if path.suffix == ".json":
        return load_json(path)
    return load_yaml(path)


def _check_guide_mode(path: Path, mode: int, allow_directory: bool) -> None:
    if stat.S_ISDIR(mode):
        if allow_directory:
            return
        raise IsADirectoryError(errno.EISDIR, os.strerror(errno.EISDIR), path)
    if not stat.S_ISREG(mode):
        raise OSError(errno.EINVAL, "not a regular file", path)


def guide_stat(path: Path, *, allow_directory: bool = False) -> os.stat_result:
    """Follow symlinks and classify a guide path before reading or resolving it."""
    try:
        result = os.stat(path)
        _check_guide_mode(path, result.st_mode, allow_directory)
    except (OSError, RuntimeError, ValueError) as error:
        raise LoadError(path, f"cannot read file: {error}", kind=LoadErrorKind.OS) from error
    return result


def read_guide_text(path: Path) -> str:
    guide_stat(path)
    try:
        # If the path changes after stat, opening a replacement FIFO must still not block.
        with open(
            path, "rb", opener=lambda name, flags: os.open(name, flags | os.O_NONBLOCK)
        ) as file:
            _check_guide_mode(path, os.fstat(file.fileno()).st_mode, allow_directory=False)
            raw = file.read()
    except OSError as error:
        raise LoadError(path, f"cannot read file: {error}", kind=LoadErrorKind.OS) from error
    return decode_utf8_bytes(raw, path)


def read_utf8_text(path: Path) -> str:
    """Read UTF-8 source and locate decode failures by line and byte offset."""
    try:
        raw = path.read_bytes()
    except OSError as error:
        raise LoadError(path, f"cannot read file: {error}", kind=LoadErrorKind.OS) from error
    return decode_utf8_bytes(raw, path)


def decode_utf8_bytes(raw: bytes, path: Path | str) -> str:
    """Decode UTF-8 bytes with a source-aware diagnostic."""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as error:
        line = raw[: error.start].count(b"\n") + 1
        raise LoadError(
            path,
            f"cannot decode UTF-8 at byte offset {error.start}",
            line,
            kind=LoadErrorKind.DECODE,
        ) from error


def _read(path: Path) -> str:
    return read_utf8_text(path)
