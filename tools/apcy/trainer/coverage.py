"""`apcy trainer coverage`: what each skill holds and what it still needs (ADR 0010, C37)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from apcy.trainer.check import option_stats, rw_target
from apcy.trainer.load import TEMPLATE_KEY, Bank, Skill


@dataclass(frozen=True)
class Target:
    written: int
    templates: int = 0
    levels: int = 1  # levels a template needs to count
    instead: int = 0  # hand-written items that stand in for missing templates


TARGETS = {
    "cy": Target(48),  # the topic drills are three or four of these
    "bc": Target(15, templates=1, levels=2, instead=25),  # 40 hand-written where no template fits
    "sat-math": Target(30, templates=2, instead=30),  # 60 hand-written where no template fits
}
MORE = {"easy": 1, "medium": 1, "hard": 2}  # of a sheet's added worked examples, at least
EXAMPLES_MIN = 6  # worked examples on a sheet, the added ones included
LEVEL_MIN_PERCENT = 20  # of the hand-written items, for each level


def _examples(skill: Skill) -> tuple[int, str]:
    """How many worked examples the sheet holds, and the ones it lacks."""
    more = skill.sheet.get("more") or []
    held = len(skill.sheet.get("worked") or []) + len(more)
    levels = Counter(example.get("level") for example in more)
    short = {level: need - levels[level] for level, need in MORE.items() if levels[level] < need}
    rest = EXAMPLES_MIN - held - sum(short.values())
    lacks = [f"{count} {level}" for level, count in short.items()]
    if rest > 0:
        lacks.append(f"{rest} of any level")
    return held, f"worked examples ({', '.join(lacks)})" if lacks else ""


def gaps(skill: Skill) -> tuple[list[str], str]:
    """What the skill lacks, and the line that describes it."""
    target = Target(rw_target(skill)) if skill.program == "sat-rw" else TARGETS[skill.program]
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
    sheet = "no"
    if skill.sheet is None:
        missing.append("sheet")
    else:
        examples, lacks = _examples(skill)
        sheet = f"yes, worked examples {examples}"
        if lacks:
            missing.append(lacks)
    line = (
        f"{skill.id}: hand-written {len(written)} (easy {levels['easy']}, medium "
        f"{levels['medium']}, hard {levels['hard']}), templates {len(families)}, "
        f"sheet {sheet}; "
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
