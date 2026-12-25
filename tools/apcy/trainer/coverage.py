"""`apcy trainer coverage`: what each skill holds and what it still needs (ADR 0010 section 2.8)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from apcy.trainer.check import RW_TARGET, option_stats
from apcy.trainer.load import TEMPLATE_KEY, Bank, Skill


@dataclass(frozen=True)
class Target:
    written: int
    templates: int = 0
    levels: int = 1  # levels a template needs to count
    instead: int = 0  # hand-written items that stand in for missing templates


TARGETS = {
    "cy": Target(14),  # the topic drills are three or four of these
    "bc": Target(3, templates=1, levels=2, instead=8),
    "sat-math": Target(5, templates=2, instead=5),  # ten hand-written where no template fits
    "sat-rw": Target(RW_TARGET),
}
LEVEL_MIN_PERCENT = 20  # of the hand-written items, for each level


def gaps(skill: Skill) -> tuple[list[str], str]:
    """What the skill lacks, and the line that describes it."""
    target = TARGETS[skill.program]
    written = [item for item in skill.items if item.origin != "template"]
    levels = Counter(item.data.get("difficulty") for item in written)
    families: dict[str, set[str]] = {}
    for item in skill.of("template"):
        if match := TEMPLATE_KEY.search(item.id):
            families.setdefault(match[1], set()).add(item.data["difficulty"])
    templates = sum(len(found) >= target.levels for found in families.values())
    need = target.written
    missing = []
    items = f"{need - len(written)} items" if len(written) < need else ""
    alone = need + target.instead - len(written)
    if templates < target.templates and alone > 0:
        short = target.templates - templates
        both = f"{short} template{'s' if short > 1 else ''}"
        if items:
            both = f"{items} and {both}"
        missing.append(f"{both} (or {alone} items alone)")
    elif items:
        missing.append(items)
    if skill.sheet is None:
        missing.append("sheet")
    line = (
        f"{skill.id}: hand-written {len(written)} (easy {levels['easy']}, medium "
        f"{levels['medium']}, hard {levels['hard']}), templates {len(families)}, "
        f"sheet {'yes' if skill.sheet is not None else 'no'}; "
        f"gap: {', '.join(missing) if missing else 'none'}"
    )
    return missing, line


def _balance(skill: Skill) -> str:
    stats = option_stats(skill.of("authored"))
    if not stats["choices"]:
        return ""
    levels = ", ".join(
        f"{level} {stats['levels'][level] * 100 // stats['total']}%"
        for level in ("easy", "medium", "hard")
    )
    positions = " ".join(f"{key} {stats['positions'][key]}" for key in "abcd")
    return (
        f"    {levels}; key is the longest option in "
        f"{stats['longest'] * 100 // stats['choices']}%; key positions {positions}"
    )


def thin_levels(skill: Skill) -> str:
    """The levels that hold under a fifth of the hand-written items (issues #545 to #554)."""
    written = [item for item in skill.items if item.origin != "template"]
    levels = Counter(item.data.get("difficulty") for item in written)
    return ", ".join(
        f"{level} {levels[level]} of {len(written)}"
        for level in ("easy", "medium", "hard")
        if levels[level] * 100 < len(written) * LEVEL_MIN_PERCENT
    )


def report(bank: Bank, skills: list[Skill]) -> tuple[list[str], int]:
    """The lines to print and the number of skills with a gap."""
    lines, short = [], 0
    for skill in skills:
        missing, line = gaps(skill)
        short += bool(missing)
        lines.append(line)
        if skill.program == "sat-rw" and (balance := _balance(skill)):
            lines.append(balance)
        if thin := thin_levels(skill):  # a note: it is not counted as a gap
            lines.append(f"    under {LEVEL_MIN_PERCENT}% of the hand-written items: {thin}")
    lines.append(f"{len(skills) - short} of {len(skills)} skills are at their targets")
    return lines, short
