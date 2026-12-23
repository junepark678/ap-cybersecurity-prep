"""Model identities and shared review evidence rules for Calculus BC and SAT."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

from apcy.rulelib import Violation

# The dotted and dashed spellings of a registered version are the same identity.
MODEL_LINES = {
    "claude-fable": ("claude-fable-5.2", "claude"),
    "claude-opus": ("claude-opus-5.5", "claude"),
    "claude-sonnet": ("claude-sonnet-5.5", "claude"),
    "gpt-astra": ("gpt-6.3-astra", "openai"),
    "gpt-sol": ("gpt-6.2-sol", "openai"),
    "gpt-terra": ("gpt-6.1-terra", "openai"),
    "gpt-luna": ("gpt-6-luna", "openai"),
}
VERSIONED_MODEL_LINES = {
    "claude-opus": ("claude-opus-5.6", "claude-opus-5.5", "claude"),
    "claude-sonnet": ("claude-sonnet-5.6", "claude-sonnet-5.5", "claude"),
}
REVISING_OUTCOMES = ("key-corrected", "item-revised", "slot-change", "withdrawn-replaced")


def model_identity(model: str, *, legacy: bool = False) -> tuple[str, str] | None:
    """Return the registered line and provider of a model identifier."""
    for line, (current, historical, family) in VERSIONED_MODEL_LINES.items():
        if model in (current, current.replace(".", "-"), historical, historical.replace(".", "-")):
            return line, family
    for line, (registered, family) in MODEL_LINES.items():
        if model in (registered, registered.replace(".", "-")):
            return line, family
        if legacy and line != "gpt-terra":
            # bc-checks/2 recognized any numeric version of a registered line.
            version = r"[0-9]+(?:[.-][0-9]+)*"
            pattern = f"gpt-{version}-{line[4:]}" if family == "openai" else f"{line}-{version}"
            if re.fullmatch(pattern, model):
                return line, family
    return None


def actor_line(actor: dict[str, str], *, legacy: bool = False) -> str | None:
    identity = model_identity(actor["model"], legacy=legacy)
    if identity is None:
        return None
    line, family = identity
    if family == actor["family"] and ("line" not in actor or actor["line"] == line):
        return line
    return None


def solver_lines(
    row: dict[str, Any], *, model_lines: bool, agreeing_only: bool = False
) -> dict[str, str]:
    """The distinct nonauthor solver lines and providers eligible for a review count."""
    author = actor_line(row["author"], legacy=not model_lines)
    lines = {}
    for solve in row["solves"]:
        if (agreeing_only and not solve["agrees"]) or (
            model_lines and (not solve["blind"] or solve["item_hash"] != row["item_hash"])
        ):
            continue
        solver = solve["solver"]
        line = actor_line(solver, legacy=not model_lines)
        if line is not None and line != author:
            lines[line] = solver["family"]
    return lines


def has_other_provider(lines: dict[str, str], author_family: str) -> bool:
    return any(family != author_family for family in lines.values())


def shared_seal(solves: Iterable[dict[str, Any]]) -> bool:
    """One sealed answer table can supply evidence for only one registered line."""
    seals: dict[str, str] = {}
    for solve in solves:
        line = actor_line(solve["solver"])
        if line is not None and seals.setdefault(solve["sealed_sha256"], line) != line:
            return True
    return False


def adjudication_rules(
    where: str, row: dict[str, Any], *, rule: str, model_lines: bool
) -> list[Violation]:
    """The decision table of the protocol, applied to the recorded outcome and solves.

    * `agree`: no solve dissents and no item was replaced.
    * `solver-error`: one line dissents, the machine check passes and two other lines agree.
    * `key-corrected`, `item-revised`, `slot-change`, `withdrawn-replaced`: the item was replaced,
      so `supersedes_hash` names the old hash and differs from the current one, and the solves on
      the row are fresh (of the current hash) and all agree.
    """
    adjudication = row["adjudication"]
    if adjudication is None:
        return []
    found: list[Violation] = []
    outcome = adjudication["outcome"]
    at = f"{where} adjudication {adjudication['id']}"
    solves = row["solves"]
    author = actor_line(row["author"], legacy=not model_lines)
    dissent = [s for s in solves if not s["agrees"]]
    dissenting_lines = {actor_line(s["solver"], legacy=not model_lines) for s in dissent}
    replaced = outcome in REVISING_OUTCOMES
    original_dissenters = adjudication.get("superseded_dissenting_lines")
    if replaced:
        if original_dissenters is None or any(
            line not in MODEL_LINES for line in original_dissenters
        ):
            found.append(
                Violation(
                    rule,
                    at,
                    str(original_dissenters),
                    "the registered dissenting lines from the superseded evidence (empty if none)",
                )
            )
    elif original_dissenters is not None:
        found.append(
            Violation(
                rule,
                at,
                str(original_dissenters),
                "superseded dissenting lines only for revising outcomes",
            )
        )
    excluded = dissenting_lines | {author} | set(original_dissenters or [])
    for model in adjudication["by"]:
        identity = model_identity(model, legacy=not model_lines)
        if identity is None or identity[0] in excluded:
            found.append(
                Violation(
                    rule,
                    at,
                    model,
                    "an adjudicator line distinct from the author and dissenters",
                )
            )
    old = adjudication["supersedes_hash"]
    if replaced:
        if old is None or old == row["item_hash"]:
            found.append(
                Violation(
                    rule,
                    at,
                    f"{outcome} with supersedes_hash {str(old)[:12] + '...' if old else 'null'}",
                    "the hash of the replaced item, different from the current item_hash",
                    "a revised item has a new hash",
                )
            )
        if dissent:
            found.append(
                Violation(
                    rule,
                    at,
                    f"{outcome} with {len(dissent)} dissenting solve(s) on the current item",
                    "fresh solves of the revised item, all agreeing",
                    "every check is repeated on the revised item by a solver who did not see the "
                    "old key",
                )
            )
    else:
        if old is not None:
            found.append(
                Violation(
                    rule,
                    at,
                    f"{outcome} with a supersedes_hash",
                    "null unless the item was replaced",
                )
            )
        if outcome == "agree" and dissent:
            found.append(
                Violation(
                    rule,
                    at,
                    f"agree with {len(dissent)} dissenting solve(s)",
                    "no dissenting solve; a key disagreement is never waived",
                    "adjudicate the dissent as solver-error or revise the item",
                )
            )
    if outcome == "solver-error":
        eligible = solver_lines(row, model_lines=model_lines)
        agreeing = {
            line: family
            for line, family in solver_lines(
                row, model_lines=model_lines, agreeing_only=True
            ).items()
            if line not in dissenting_lines
        }
        author_family = row["author"]["family"]
        cross_family_required = not model_lines or has_other_provider(eligible, author_family)
        if not dissent:
            found.append(
                Violation(rule, at, "solver-error with no dissenting solve", "one dissent")
            )
        elif len(dissenting_lines) > 1:
            found.append(
                Violation(
                    rule,
                    at,
                    f"solver-error with {len(dissenting_lines)} dissenting lines",
                    "one dissenting line; otherwise the item is ambiguous and revised",
                )
            )
        if len(agreeing) < 2 or (
            cross_family_required and not has_other_provider(agreeing, author_family)
        ):
            found.append(
                Violation(
                    rule,
                    where,
                    f"solver-error with {len(agreeing)} agreeing lines",
                    "2 agreeing lines including one from another family"
                    if cross_family_required
                    else "2 agreeing lines distinct from the author's and the dissenter's",
                )
            )
        machine = row["machine"]
        if machine["kind"] == "none" or machine["result"] != "pass":
            found.append(
                Violation(
                    rule,
                    at,
                    f"solver-error with machine kind {machine['kind']}, result {machine['result']}",
                    "a machine check that passed",
                    "an editorial check that the solvers do not both confirm is item-revised",
                )
            )
    return found
