"""Hook registry: a hook name in an item's `verification.hook` maps to a function here."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence

from apcy.verify.items import OPTION_LABELS, ParsedItem

# A hook gets the printed item and says, for each option in printed order, whether the option
# satisfies the question's predicate. A sequence of four bools (A, B, C, D) or a mapping from
# option label to bool.
HookResult = Sequence[bool] | Mapping[str, bool]
Hook = Callable[[ParsedItem], HookResult]

NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_-]*\.[a-z0-9][a-z0-9_.:-]*$")

_HOOKS: dict[str, Hook] = {}


class UnknownHook(LookupError):
    """The item names a hook that is not registered."""


class HookResultError(ValueError):
    """A hook returned something other than one real bool per option."""


def hook(name: str) -> Callable[[Hook], Hook]:
    """Register a function as hook `name`, written `<helper>.<recipe>` (`firewall.packet-allowed`).

    The part before the first dot is the helper the recipe belongs to.
    """
    if not NAME_PATTERN.fullmatch(name):
        raise ValueError(f"bad hook name {name!r}: use <helper>.<recipe>, lower case")

    def register(function: Hook) -> Hook:
        if name in _HOOKS:
            raise ValueError(f"hook {name!r} is registered twice")
        _HOOKS[name] = function
        return function

    return register


def load_builtin_hooks() -> None:
    """Import the hook modules so their decorators run."""
    from apcy.verify import hooks  # noqa: F401


def registered() -> dict[str, Hook]:
    load_builtin_hooks()
    return dict(_HOOKS)


def helpers() -> list[str]:
    return sorted({name.split(".", 1)[0] for name in registered()})


def lookup(name: str) -> Hook:
    """The registered function, or UnknownHook with a message that says what is missing."""
    known = registered()
    if name in known:
        return known[name]
    helper = name.split(".", 1)[0] if "." in name else name
    if helper not in helpers():
        raise UnknownHook(
            f"unknown helper {helper!r} in hook {name!r} (helpers: {', '.join(helpers())})"
        )
    options = sorted(n for n in known if n.startswith(helper + "."))
    raise UnknownHook(f"unknown hook {name!r} (hooks of {helper}: {', '.join(options)})")


def normalize_result(result: HookResult) -> list[bool]:
    """Four real bools in printed order. Anything else is a bug in the hook, not a wrong key."""
    if isinstance(result, Mapping):
        if set(result) != set(OPTION_LABELS):
            raise HookResultError(f"hook returned labels {sorted(result)}, expected A, B, C, D")
        values = [result[label] for label in OPTION_LABELS]
    elif isinstance(result, Sequence) and not isinstance(result, str):
        values = list(result)
    else:
        raise HookResultError(f"hook returned {type(result).__name__}, expected four bools")
    if len(values) != len(OPTION_LABELS):
        raise HookResultError(f"hook returned {len(values)} results for 4 options")
    if not all(isinstance(value, bool) for value in values):
        raise HookResultError("hook results must be real bools (True or False), one per option")
    return values
