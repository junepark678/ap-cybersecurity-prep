"""Read top-level Check yourself lists from the unit guides."""

from __future__ import annotations

import stat
from pathlib import Path

from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode

from apcy.dupes.bank import Bank, Unit
from apcy.dupes.normalize import RegistryMasks, normalize, tokens
from apcy.study import TAG, _plain_text
from apcy.yamlio import LoadError, LoadErrorKind, guide_stat, read_guide_text

DEFAULT_ROOT = Path("study/guides")
PATTERN = "unit-*.md"


def _text(block: SyntaxTreeNode) -> str:
    if block.type == "inline" and block.token is not None:
        return _plain_text(block.token)
    return " ".join(
        _text(child)
        for child in block.children
        if child.type not in {"bullet_list", "ordered_list"}
    )


def _marker(block: SyntaxTreeNode) -> bool:
    # Markdown may group a marker with preceding prose in a single paragraph.
    for node in block.children:
        if node.type != "inline" or node.token is None:
            continue
        lines = [""]
        for token in node.token.children or []:
            if token.type in {"softbreak", "hardbreak"}:
                lines.append("")
            elif token.type in {"text", "image"}:
                lines[-1] += token.content
            elif token.type == "code_inline":
                lines[-1] += "`" + token.content + "`"
        if TAG.sub("", lines[-1]).strip().removesuffix(":").casefold() == "check yourself":
            return True
    return False


def _read(path: Path, bank: Bank, masks: RegistryMasks | None) -> None:
    blocks = SyntaxTreeNode(MarkdownIt("commonmark").parse(read_guide_text(path))).children
    found = False
    for i, block in enumerate(blocks):
        if block.type not in {"paragraph", "heading"}:
            continue
        if not _marker(block):
            continue
        found = True
        if i + 1 == len(blocks) or blocks[i + 1].type != "ordered_list":
            bank.errors.append(f"{path}:{block.map[0] + 1}: expected numbered Check yourself list")
            continue
        for question in blocks[i + 1].children:
            location = f"{path}:{question.map[0] + 1}"
            body = normalize(_text(question), masks)
            if not tokens(body):
                bank.errors.append(f"{location}: empty Check yourself question")
                continue
            bank.units.append(
                Unit(
                    id=location,
                    path=location,
                    kind="question",
                    bank="guide",
                    exam="",
                    lo=(),
                    fingerprint=None,
                    group=None,
                    context=[],
                    body=[body],
                    options=[],
                    options_light=[],
                )
            )
    if not found:
        bank.errors.append(f"{path}: no Check yourself list found (see docs/dupes.md)")


def load_guides(bank: Bank, roots: list[Path] | None, masks: RegistryMasks | None) -> None:
    """An absent default bank is optional. Every explicitly named input must contribute."""
    seen: set[Path] = set()
    for root in roots or [DEFAULT_ROOT]:
        try:
            root_stat = guide_stat(root, allow_directory=True)
        except LoadError as error:
            if (
                roots is None
                and isinstance(error.__cause__, FileNotFoundError)
                and not root.is_symlink()
            ):
                continue
            bank.errors.append(str(error))
            continue
        directory = stat.S_ISDIR(root_stat.st_mode)
        if directory:
            paths = sorted(root.glob(PATTERN))
        else:
            paths = [root] if root.match(PATTERN) else []
        if not paths and (roots is not None or not directory):
            bank.errors.append(f"{root}: expected a {PATTERN} file or directory containing one")
        for path in paths:
            try:
                guide_stat(path)
                try:
                    key = path.resolve(strict=True)
                except (OSError, RuntimeError) as error:
                    raise LoadError(
                        path, f"cannot read file: {error}", kind=LoadErrorKind.OS
                    ) from error
                if key in seen:
                    continue
                _read(path, bank, masks)
                seen.add(key)
            except LoadError as error:
                bank.errors.append(f"{path}: cannot read guide: {error}")
    if bank.guide_count and not bank.exam_count:
        bank.errors.append(
            "ERROR: No exam items or FRQ parts to compare with Check yourself questions. "
            "Supply an exam directory or populate exams/ (fixtures skipped by default)."
        )
