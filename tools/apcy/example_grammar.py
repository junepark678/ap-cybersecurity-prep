"""Closed grammar for the commands that runnable study examples may execute.

Each executable has an explicit allow-list of options and positional forms; every
option must come before the first operand. Anything
not described here is rejected, so there is no general option parser to confuse: an
unknown subcommand, an unknown flag, or a flag-like filename never reaches
``subprocess``. Every filename must be a plain relative name inside the example's
temporary directory.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


class GrammarError(ValueError):
    """Raised when a command line is outside the closed grammar."""


_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*")
_UNSAFE = re.compile(r"[|&;<>`$\n\r]")
_FILE = "file"  # sentinel: a plain relative filename inside the temporary directory


def _pattern(expression: str) -> re.Pattern[str]:
    return re.compile(expression)


_INTEGER = _pattern(r"[1-9][0-9]{0,3}")
_HEX = _pattern(r"(?:[0-9a-fA-F]{2}){1,64}")
_SECRET = _pattern(r"[A-Za-z0-9_.+=-]{1,64}")
_PASS = _pattern(r"pass:[A-Za-z0-9_.+=-]{1,64}")
_CIPHER = _pattern(r"aes-(?:128|256)-(?:cbc|ctr)")
_DIGEST = _pattern(r"sha(?:256|384|512)")
_PKEYOPT = _pattern(r"rsa_padding_mode:(?:oaep|pkcs1|pss)|rsa_oaep_md:sha256|rsa_mgf1_md:sha256")


@dataclass(frozen=True)
class Form:
    """One accepted shape for a command: options, required options and positionals."""

    flags: frozenset[str] = frozenset()
    options: dict[str, object] = field(default_factory=dict)
    required: frozenset[str] = frozenset()
    one_of: tuple[frozenset[str], ...] = ()
    positional: object | None = None  # _FILE or a compiled pattern
    positional_range: tuple[int, int] = (0, 0)
    leading: tuple[str, ...] = ()  # fixed words that must come first


def _flags(*names: str) -> frozenset[str]:
    return frozenset(names)


_FORMS: dict[tuple[str, ...], Form] = {
    ("openssl", "enc"): Form(
        flags=_flags("-e", "-d", "-a", "-pbkdf2", "-nosalt"),
        options={
            "-in": _FILE,
            "-out": _FILE,
            "-pass": _PASS,
            "-K": _HEX,
            "-iv": _HEX,
        },
        required=_flags("-in"),
        one_of=(frozenset({"-aes-128-cbc", "-aes-256-cbc", "-aes-128-ctr", "-aes-256-ctr"}),),
    ),
    ("openssl", "dgst"): Form(
        flags=_flags("-hex", "-r"),
        options={"-hmac": _SECRET},
        one_of=(frozenset({"-sha256", "-sha384", "-sha512"}),),
        positional=_FILE,
        positional_range=(1, 1),
    ),
    ("openssl", "genrsa"): Form(
        options={"-out": _FILE},
        required=_flags("-out"),
        positional=_pattern(r"2048|3072|4096"),
        positional_range=(1, 1),
    ),
    ("openssl", "rsa"): Form(
        flags=_flags("-pubin", "-pubout", "-noout", "-text"),
        options={"-in": _FILE, "-out": _FILE},
        required=_flags("-in"),
    ),
    ("openssl", "pkeyutl"): Form(
        flags=_flags("-pubin", "-rawin"),
        options={
            "-inkey": _FILE,
            "-in": _FILE,
            "-out": _FILE,
            "-sigfile": _FILE,
            "-pkeyopt": _PKEYOPT,
            "-digest": _DIGEST,
        },
        required=_flags("-inkey", "-in"),
        one_of=(frozenset({"-encrypt", "-decrypt", "-sign", "-verify"}),),
    ),
    ("openssl", "rand"): Form(
        flags=_flags("-hex", "-base64"),
        options={"-out": _FILE},
        positional=_INTEGER,
        positional_range=(1, 1),
    ),
    ("sha256sum",): Form(positional=_FILE, positional_range=(1, 8)),
    ("shasum",): Form(
        options={"-a": _pattern(r"256|512")},
        required=_flags("-a"),
        positional=_FILE,
        positional_range=(1, 8),
    ),
    ("ls",): Form(
        flags=_flags("-l", "-a", "-la", "-al"), positional=_FILE, positional_range=(0, 8)
    ),
    ("chmod",): Form(
        leading=("mode",),
        positional=_FILE,
        positional_range=(1, 8),
    ),
    ("stat",): Form(
        options={"-c": _pattern(r"%a|%A|%U|%s|%n")},
        required=_flags("-c"),
        positional=_FILE,
        positional_range=(1, 8),
    ),
    ("cat",): Form(positional=_FILE, positional_range=(1, 8)),
    ("mkdir",): Form(flags=_flags("-p"), positional=_FILE, positional_range=(1, 8)),
    ("touch",): Form(positional=_FILE, positional_range=(1, 8)),
}

_MODE = _pattern(r"[0-7]{3,4}|[ugoa]{1,3}[+-][rwx]{1,3}")
_PRINTF_BAD_DIRECTIVE = _pattern(r"%(?![sd%])")


def _check_file(value: str, directory: Path) -> None:
    """A filename must be a plain relative name that stays inside ``directory``."""
    if not value or value.startswith("-") or value.startswith("/"):
        raise GrammarError(f"file name must be a plain relative name: {value!r}")
    parts = value.split("/")
    if any(part in {"", ".", ".."} or not _NAME.fullmatch(part) for part in parts):
        raise GrammarError(f"file name must be a plain relative name: {value!r}")
    root = directory.resolve()
    if not (directory / value).resolve().is_relative_to(root):
        raise GrammarError("file access must stay inside the temporary directory")


def _check_value(spec: object, value: str, directory: Path, label: str) -> None:
    if spec == _FILE:
        _check_file(value, directory)
    elif isinstance(spec, re.Pattern):
        if not spec.fullmatch(value):
            raise GrammarError(f"unsupported value for {label}: {value!r}")
    else:  # pragma: no cover - grammar table error
        raise AssertionError(label)


def _check_form(argv: list[str], form: Form, directory: Path) -> None:
    args = list(argv)
    if form.leading:
        if not args or not _MODE.fullmatch(args[0]):
            raise GrammarError("chmod requires an octal or symbolic mode")
        args = args[1:]
    seen: set[str] = set()
    positionals: list[str] = []
    index = 0
    while index < len(args):
        arg = args[index]
        index += 1
        if not arg.startswith("-"):
            positionals.append(arg)
            continue
        if positionals:
            # Real tools (OpenSSL's `-r`, GNU getopt permutation) may treat a later
            # option-shaped token as an option or a filename; the grammar accepts neither.
            raise GrammarError(f"option after operand is not allowed: {arg}")
        if arg in seen:
            raise GrammarError(f"repeated option: {arg}")
        if arg in form.flags or any(arg in group for group in form.one_of):
            seen.add(arg)
        elif arg in form.options:
            if index >= len(args):
                raise GrammarError(f"option {arg} needs a value")
            _check_value(form.options[arg], args[index], directory, arg)
            index += 1
            seen.add(arg)
        else:
            raise GrammarError(f"unsupported option: {arg}")
    missing = form.required - seen
    if missing:
        raise GrammarError(f"missing required option: {', '.join(sorted(missing))}")
    for group in form.one_of:
        if len(group & seen) != 1:
            raise GrammarError(f"exactly one of {', '.join(sorted(group))} is required")
    low, high = form.positional_range
    if not low <= len(positionals) <= high:
        raise GrammarError("unexpected number of arguments")
    for value in positionals:
        _check_value(form.positional, value, directory, "argument")


def _check_printf(args: list[str]) -> None:
    if (
        not args
        or args[0].startswith("-")
        or len(args[0]) > 200
        or _PRINTF_BAD_DIRECTIVE.search(args[0])
        or any(len(arg) > 1000 for arg in args[1:])
    ):
        raise GrammarError("unsupported printf format")


def validate_argv(argv: list[str], directory: Path) -> None:
    """Raise :class:`GrammarError` unless ``argv`` is in the closed grammar."""
    if not argv:
        raise GrammarError("empty command")
    if any(_UNSAFE.search(arg) for arg in argv):
        raise GrammarError("unsafe shell syntax in command")
    command = argv[0]
    if command == "printf":
        _check_printf(argv[1:])
        return
    if command == "openssl":
        if len(argv) < 2 or ("openssl", argv[1]) not in _FORMS:
            raise GrammarError("openssl subcommand is outside the allow-list")
        _check_form(argv[2:], _FORMS[("openssl", argv[1])], directory)
        return
    if (command,) not in _FORMS:
        raise GrammarError("command is outside the allow-list")
    _check_form(argv[1:], _FORMS[(command,)], directory)
