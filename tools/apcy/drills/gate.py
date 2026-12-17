"""Hold generated Markdown to the `study` namespace and the safety and text gates, in memory.

The same checks `apcy registry check`, `apcy lint safety` and `apcy lint style` run on files under
`study/drills/`, applied before anything is written: every address, host, account, organization
and file name must belong to `study` (or, for a file name, to no namespace), every address and
domain must be reserved, no real organization may appear, and the text must not be broken.

Drills also stay inert: an attack indicator appears only as the token a reviewer recognizes (a
bare `<script>` tag, SQL delimiters and keywords as separate tokens, `../` steps ending in
`[omitted]`), never as a working input.
"""

from __future__ import annotations

import re
from pathlib import Path

from apcy.content_artifacts import harvest
from apcy.content_lint import (
    ConfigError,
    broken_text,
    leak_errors,
    leak_patterns,
    load_denylist,
    load_lexicon,
    load_registry,
    ownership_errors,
    safety_errors,
    where,
)
from apcy.content_text import scan_text
from apcy.study import markdown_segments

NAMESPACE = "study"
NOT_INERT = re.compile(
    r"</script|<script(?!>)|<script>(?![,\]`\s])|javascript:|\bon(?:error|load|click|mouseover)\s*="
    r"|etc/passwd|(?-i:\b(?:UNION|SELECT|DROP|INSERT|DELETE|EXEC)\b)|;\s*--"
    r"|\.\./(?!\.\./|\[omitted\])",
    re.IGNORECASE,
)


LINK_TARGET = re.compile(r"\]\([^)\s]*\)")


def inert_errors(relative: str, text: str) -> list[str]:
    """Anything in the document, raw HTML included, that reads as part of a working attack input
    rather than an inert indicator. Relative link targets (`](../x.md)`) are not content."""
    text = LINK_TARGET.sub(lambda match: "]" + " " * (len(match.group(0)) - 1), text)
    return [
        f"{relative}: line {text.count(chr(10), 0, match.start()) + 1}: "
        f"{match.group(0)!r} is more than an inert indicator"
        for match in NOT_INERT.finditer(text)
    ]


def gate_errors(files: dict[str, str], root: Path) -> list[str]:
    """Problems with Markdown documents (relative path -> text) checked against `root`'s registry
    and word lists. Empty when every document passes."""
    errors: list[str] = []
    registry = load_registry(root, errors)
    if registry is None:
        return errors or ["registry could not be read"]
    try:
        lexicon = load_lexicon(root, registry)
        denied = load_denylist(root)
    except ConfigError as error:
        return [str(error)]
    leaks = leak_patterns(registry)
    for relative, text in files.items():
        for problem in broken_text(text):
            errors.append(f"{relative}: text contains {problem}")
        errors.extend(inert_errors(relative, text))
        for segment in markdown_segments(text):
            for artifact in harvest(
                segment.text, segment.ctx, lexicon, segment.file_field, segment.inline_code
            ):
                errors.extend(ownership_errors(registry, NAMESPACE, artifact, relative, segment))
                errors.extend(safety_errors(artifact, relative, segment))
            for name in denied.findall(scan_text(segment.text)):
                errors.append(
                    where(relative, name, "organization is on the real-org denylist", segment.field)
                )
            errors.extend(leak_errors(leaks, NAMESPACE, relative, segment))
    return sorted(set(errors))
