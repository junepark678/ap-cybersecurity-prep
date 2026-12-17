"""Markdown reports: build/dupes.md (pairs, scores, normalized diff) and build/leaks.md."""

from __future__ import annotations

import difflib
from dataclasses import dataclass, field

from apcy.dupes.bank import Bank
from apcy.dupes.checks import DRILL_EXAM_FAIL_AT, FINGERPRINT_FAIL_AT, GUIDE_FAIL_AT, Finding, Leak
from apcy.dupes.waivers import Waiver

DIFF_LIMIT = 40
DETAIL_LIMIT = 200  # pairs written out in full (with their diff) per section; the rest is counted
TABLE_LIMIT = 1000  # rows of the reported-pairs table


@dataclass
class Outcome:
    """Findings split by what the gate does with them."""

    failing: list[tuple[Finding, list[str]]] = field(default_factory=list)
    waived: list[tuple[Finding, list[str], Waiver]] = field(default_factory=list)
    reported: list[Finding] = field(default_factory=list)
    unused_waivers: list[Waiver] = field(default_factory=list)


def classify(findings: list[Finding], waivers: list[Waiver], fail_at: float) -> Outcome:
    outcome = Outcome()
    by_pair = {waiver.pair: waiver for waiver in waivers}
    used: set[frozenset[str]] = set()
    for finding in findings:
        reasons = finding.failing(fail_at)
        pair = frozenset((finding.a.id, finding.b.id))
        if not reasons:
            outcome.reported.append(finding)
        elif pair in by_pair and not finding.crosses_banks:
            outcome.waived.append((finding, reasons, by_pair[pair]))
            used.add(pair)
        else:
            outcome.failing.append((finding, reasons))
    outcome.unused_waivers = [w for w in waivers if w.pair not in used]
    return outcome


def describe(finding: Finding, reasons: list[str], fail_at: float) -> list[str]:
    lines = []
    if "similarity" in reasons:
        threshold = finding.threshold(fail_at)
        lines.append(f"similarity {finding.score:.3f} (fails at {threshold:.2f})")
    if "options" in reasons:
        lines.append("same option set after normalization and sorting")
    if "fingerprint" in reasons:
        shared = ", ".join(finding.fingerprint_equal)
        lines.append(
            f"fingerprint: {len(finding.fingerprint_equal)} of 4 parts equal in LO "
            f"{finding.fingerprint_lo} ({shared}; fails at {FINGERPRINT_FAIL_AT})"
        )
    return lines


def summary_line(finding: Finding, reasons: list[str], fail_at: float) -> str:
    return f"{finding.a.id} <-> {finding.b.id}: " + "; ".join(describe(finding, reasons, fail_at))


def _diff(finding: Finding) -> list[str]:
    a, b = finding.a, finding.b
    left, right = a.sections(), b.sections()
    if finding.similar_by == "prompt":
        left = [f"prompt: {line}" for line in a.body]
        right = [f"prompt: {line}" for line in b.body]
    elif finding.similar_by == "body":
        left = [line for line in left if not line.startswith("stimulus: ")]
        right = [line for line in right if not line.startswith("stimulus: ")]
    lines = list(difflib.unified_diff(left, right, a.id, b.id, lineterm="", n=0))
    if not lines:
        return ["(normalized texts are identical)"]
    if len(lines) > DIFF_LIMIT:
        lines = [*lines[:DIFF_LIMIT], f"... {len(lines) - DIFF_LIMIT} more diff lines"]
    return [line.replace("```", "'''") for line in lines]


def _pair_section(
    finding: Finding, reasons: list[str], fail_at: float, waiver: Waiver | None = None
) -> list[str]:
    a, b = finding.a, finding.b
    out = [f"### `{a.id}` and `{b.id}`", ""]
    out.append(f"- score: {finding.score:.3f} ({finding.similar_by} text)")
    out.append(f"- banks: {a.bank} / {b.bank}; files: `{a.path}`, `{b.path}`")
    for line in describe(finding, reasons, fail_at):
        out.append(f"- {line}")
    if waiver is not None:
        out.append(f"- waived: {waiver.reason}")
    out += ["", "Normalized diff (stimulus, stem or prompt, then sorted options):", ""]
    out += ["```diff", *_diff(finding), "```", ""]
    return out


def _rest_summary(findings: list[Finding]) -> list[str]:
    """One line for the pairs that get no section: how many, and the span of their scores."""
    scores = [finding.score for finding in findings]
    return [f"Their scores run from {min(scores):.3f} to {max(scores):.3f}.", ""]


def _more(count: int, what: str) -> list[str]:
    return [f"... and {count} more {what} not detailed here.", ""]


def guide_summary(bank: Bank) -> str:
    questions, exams = bank.guide_count, bank.exam_count
    return (
        f"Check yourself: guide questions={questions}, exam units={exams}, "
        f"comparisons={questions * exams} (fails at {GUIDE_FAIL_AT:.2f})"
    )


def render_dupes(
    bank: Bank,
    outcome: Outcome,
    report_at: float,
    fail_at: float,
    errors: list[str],
) -> str:
    items = sum(1 for u in bank.units if u.kind == "item")
    parts = sum(u.kind == "frq-part" for u in bank.units)
    drills = sum(1 for u in bank.units if u.bank == "drill")
    out = [
        "# Near-duplicate report",
        "",
        "Written by `apcy dupes`. Similarity is the Jaccard index of word 5-grams over normalized "
        "stimulus, stem and sorted options; a pair inside one set or one FRQ is scored without "
        "the stimulus or sources it shares. Details: `docs/dupes.md`.",
        "",
        "| | |",
        "|---|---|",
        f"| items | {items} |",
        f"| FRQ parts | {parts} |",
        f"| drill-bank units | {drills} |",
        f"| failing pairs | {len(outcome.failing)} |",
        f"| waived pairs | {len(outcome.waived)} |",
        f"| reported pairs ({report_at:.2f} up to {fail_at:.2f}) | {len(outcome.reported)} |",
        "",
    ]
    if drills:
        out += [
            f"Drills vs exams: {drills} × {bank.exam_count} units "
            f"(fails at {min(DRILL_EXAM_FAIL_AT, fail_at):.2f}).",
            "",
        ]
    if bank.guide_count:
        out += [
            f"{guide_summary(bank)}. The higher of prompt-only and full-text similarity counts.",
            "",
        ]
    if errors:
        out += ["## Problems", ""] + [f"- {error}" for error in errors] + [""]
    out += ["## Failing pairs", ""]
    if outcome.failing:
        for finding, reasons in outcome.failing[:DETAIL_LIMIT]:
            out += _pair_section(finding, reasons, fail_at)
        if len(outcome.failing) > DETAIL_LIMIT:
            rest = outcome.failing[DETAIL_LIMIT:]
            out += _more(len(rest), "failing pairs (every one is also printed by the command)")
            out += _rest_summary([finding for finding, _ in rest])
    else:
        out += ["None.", ""]
    out += ["## Waived pairs", ""]
    if outcome.waived:
        for finding, reasons, waiver in outcome.waived[:DETAIL_LIMIT]:
            out += _pair_section(finding, reasons, fail_at, waiver)
        if len(outcome.waived) > DETAIL_LIMIT:
            rest_waived = outcome.waived[DETAIL_LIMIT:]
            out += _more(len(rest_waived), "waived pairs")
            out += _rest_summary([finding for finding, _, _ in rest_waived])
    else:
        out += ["None.", ""]
    out += [f"## Reported pairs ({report_at:.2f} up to {fail_at:.2f}, not failing)", ""]
    if outcome.reported:
        out += ["| pair | score | banks |", "|---|---|---|"]
        for finding in outcome.reported[:TABLE_LIMIT]:
            out.append(
                f"| `{finding.a.id}` / `{finding.b.id}` | {finding.score:.3f} | "
                f"{finding.a.bank} / {finding.b.bank} |"
            )
        out.append("")
        if len(outcome.reported) > TABLE_LIMIT:
            out += _more(len(outcome.reported) - TABLE_LIMIT, "reported pairs")
        for finding in outcome.reported[:DETAIL_LIMIT]:
            out += _pair_section(finding, [], fail_at)
        if len(outcome.reported) > DETAIL_LIMIT:
            rest_reported = outcome.reported[DETAIL_LIMIT:]
            out += _more(len(rest_reported), "reported pairs without a diff")
            out += _rest_summary(rest_reported)
    else:
        out += ["None.", ""]
    if outcome.unused_waivers:
        out += ["## Waivers that matched no failing pair", ""]
        out += [
            f"- `{'`, `'.join(sorted(w.pair))}`: {w.reason}" for w in outcome.unused_waivers
        ] + [""]
    return "\n".join(out)


def render_leaks(leaks: list[Leak]) -> str:
    out = [
        "# Leak candidates",
        "",
        "Written by `apcy dupes`. Report only: nothing here fails the gate. Each row says that "
        "text which gives away an item's answer (its key text or a distinctive phrase of its "
        "explanation) also appears in another item's stem, stimulus or options, or in the FRQ's "
        "sources and prompts, in the same exam. Drafters, the A3.12 reviewers and the assemblers "
        "decide what is a real leak.",
        "",
        f"Candidates: {len(leaks)}",
        "",
    ]
    if not leaks:
        return "\n".join(out + ["None.", ""])
    exam = None
    for leak in leaks:
        if leak.exam != exam:
            exam = leak.exam
            out += [
                "",
                f"## {exam}",
                "",
                "| item | gives away | where it appears | text |",
                "|---|---|---|---|",
            ]
        phrase = leak.phrase.replace("|", "\\|")
        out.append(f"| `{leak.source}` | {leak.what} | `{leak.target}` {leak.where} | {phrase} |")
    out.append("")
    return "\n".join(out)
