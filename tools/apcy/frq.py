"""Mechanical checks for free-response records (`apcy frq check`, `apcy frq gate`).

The checks reuse the A0.5 helpers under `apcy.verify` (address parsing, the firewall rule
evaluator, the chmod arithmetic and the chmod command reader); nothing here re-implements them.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from apcy import blocks
from apcy.schemas import schema_errors
from apcy.verify.helpers import addresses, firewall, logs, permissions
from apcy.verify.hooks.permissions import find_command
from apcy.verify.items import blocks_text, inline_text
from apcy.yamlio import LoadError, load_yaml

Problem = tuple[str, str]

ALLOWED_VERBS = {"Identify", "Explain", "Describe", "Determine", "Write"}

# fx-mini and fx-verify are intentionally partial contract samples (parts A and B only, four
# points, a category-1 skill). They are exempt from the A-E, 14-point and skill-category rules
# only when the file is exams/fixtures/<name>/frq.yaml; every other check still applies. The
# exemption is keyed on the path as well as the exam id, so a real exam cannot claim it.
PARTIAL_FIXTURES = frozenset({"fx-mini", "fx-verify"})
ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = ROOT / "exams" / "fixtures"
ISO_FIXTURES = PARTIAL_FIXTURES | {"fx-full"}
CALIBRATION = ROOT / "specs" / "calibration.yaml"
LOG_FAMILIES = ("web_log_compact", "web_log_combined", "auth_log", "firewall_log", "system_log")
LogProfile = dict[str, tuple[re.Pattern[str], bool]]

# The only verification hooks an FRQ part may name. `kind: computed` with any other hook (an
# item hook, a misspelling, an invented name) is an error, never a pass: nothing would run it.
FIREWALL_HOOK = "frq.firewall-verdict"
CHMOD_HOOK = "frq.chmod-result"
FRQ_HOOKS = (FIREWALL_HOOK, CHMOD_HOOK)

_ROW_CITATION = re.compile(r"\brows?\s+(\d+(?:\s*(?:,|and|&|to|–|—|-)\s*\d+)*)", re.IGNORECASE)
_NUMBER = re.compile(r"\d+")
_SOURCE_ID = re.compile(r"\bS([1-9][0-9]?)\b")
_PORT = re.compile(r"\b(?:port|dport|sport|dpt|spt)\b\s*[=:]?\s*(-?\d+)\b", re.IGNORECASE)
# A dotted quad, or an IPv6 candidate written with `::` or all eight groups. A clock time such
# as 10:15:03 is not an address.
_IP = re.compile(
    r"(?<![\w.:])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])"
    r"|(?<![\w:])(?:[0-9a-fA-F]{0,4}:){1,7}:[0-9a-fA-F:]*(?![\w:])"
    r"|(?<![\w:])(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}(?![\w:])"
)

# Only the three original contract fixtures print ISO timestamps and invented daemon messages.
FIXTURE_LOG_PROFILE = {
    "authentication": re.compile(r"\b(?:sshd|sudo|su|login|passwd|authentication|auth)\b", re.I),
    "web access": re.compile(r"\b(?:GET|POST|PUT|DELETE|HEAD)\s+\S+\s+HTTP/\d", re.I),
    "firewall": re.compile(r"\b(?:firewall|UFW|ALLOW|BLOCK|DENY)\b", re.I),
    "system": re.compile(r"^\d{4}-\d\d-\d\dT\S+\s+\S+\s+\S+\[\d+\]:\s+.+$"),
}


def _examples_text(examples: Any) -> str:
    return "\n".join(inline_text(example) for example in examples or [])


def _source_rows(source: dict[str, Any]) -> set[int]:
    return set(blocks.row_numbers(source.get("blocks")))


def _source_lines(source: dict[str, Any]) -> list[tuple[int, str]]:
    """(block index, line) for every code line and log row of a source."""
    lines: list[tuple[int, str]] = []
    for block_index, block in enumerate(source.get("blocks", [])):
        if block.get("type") == "code":
            texts = inline_text(block.get("text", "")).splitlines()
        elif block.get("type") == "log":
            texts = [str(row.get("text", "")) for row in block.get("rows", [])]
        else:
            continue
        lines += [(block_index, text) for text in texts if text.strip()]
    return lines


def _table_blocks(source: dict[str, Any]) -> list[dict[str, Any]]:
    return [b for b in source.get("blocks", []) if b.get("type") == "table"]


def _is_permission_source(source: dict[str, Any]) -> bool:
    return (
        "permission" in str(source.get("title", "")).lower()
        or "permission" in str(source.get("id", "")).lower()
    )


def _load_log_profile() -> LogProfile:
    formats = load_yaml(CALIBRATION)["formats"]
    profile = {}
    for family in LOG_FAMILIES:
        entry = formats[family]
        numbering = entry["row_numbering"]
        if numbering not in {"one-based prefix", "none"}:
            raise ValueError(f"unsupported row numbering for {family}: {numbering!r}")
        profile[family] = (re.compile(entry["grammar"]), numbering == "one-based prefix")
    return profile


def _log_time(text: str, number: int, profile: LogProfile | None) -> tuple[datetime, bool]:
    """Return the timestamp and whether the row omits the year."""
    if profile is None:
        if not any(pattern.search(text) for pattern in FIXTURE_LOG_PROFILE.values()):
            raise ValueError("row does not match a fixture log-family pattern")
        return datetime.fromisoformat(text.split(maxsplit=1)[0]), False

    parsed = logs.parse_row(text)
    family = parsed.family
    # The generic syslog grammar also accepts broken firewall messages as arbitrary prose.
    message = parsed.fields.get("message", "")
    if re.match(r"\s*\[?UFW\b", message, re.I) or re.search(r"\bIN=\S* OUT=\S* SRC=", message):
        family = "firewall_log"
    if family == "auth_log":
        logs.source_address(parsed)
    if family not in profile:
        raise ValueError(f"{family} is not an FRQ log family")
    pattern, numbered = profile[family]
    if parsed.number is not None and parsed.number != number:
        raise ValueError(f"printed row number {parsed.number} disagrees with n={number}")
    # The schema stores n separately. Reconstruct the printed line only for numbered formats.
    line = f"{number} - {text}" if numbered and parsed.number is None else text
    if not pattern.fullmatch(line):
        raise ValueError(f"row does not match the {family} log-family pattern")
    return parsed.time, parsed.year_assumed


def _check_log(
    source: dict[str, Any], source_index: int, profile: LogProfile | None
) -> list[Problem]:
    problems: list[Problem] = []
    where = f"sources[{source_index}].blocks"
    prior: datetime | None = None
    prior_year_assumed = False
    found = False
    for block_path, block in blocks.iter_blocks(source.get("blocks"), where):
        if block.get("type") != "log":
            continue
        found = True
        for row_index, row in enumerate(block["rows"]):
            field = f"{block_path}.rows[{row_index}].text"
            text = row["text"]
            try:
                current, year_assumed = _log_time(text, row["n"], profile)
            except ValueError as error:
                problems.append((field, f"invalid log row or timestamp: {error}"))
            else:
                if prior is not None:
                    if (current.tzinfo is None) != (prior.tzinfo is None):
                        problems.append((field, "timestamp zone differs from the previous row's"))
                    elif year_assumed != prior_year_assumed:
                        problems.append((field, "cannot compare timestamps with and without years"))
                    elif current < prior:
                        problems.append((field, "timestamp decreases from the previous row"))
                prior, prior_year_assumed = current, year_assumed
            for match in _PORT.finditer(text):
                port = int(match.group(1))
                if not 1 <= port <= 65535:
                    problems.append((field, f"port {port} is outside 1-65535"))
            for match in _IP.finditer(text):
                try:
                    addresses.parse_address(match.group(0))
                except ValueError as error:
                    problems.append((field, f"invalid address {match.group(0)!r}: {error}"))
    if source.get("kind") == "log" and not found:
        problems.append((where, "a log source must contain a log block"))
    return problems


def _check_firewall_tables(source: dict[str, Any], source_index: int) -> list[Problem]:
    problems: list[Problem] = []
    named_rules = (
        "firewall" in str(source.get("title", "")).lower()
        and "rule" in str(source.get("title", "")).lower()
    )
    for block_index, table in enumerate(_table_blocks(source)):
        columns = table.get("columns", [])
        if not (firewall.is_rule_header(columns) or named_rules):
            continue
        field = f"sources[{source_index}].blocks[{block_index}]"
        try:
            firewall.parse_rule_table(columns, table.get("rows", []))
        except ValueError as error:
            problems.append((field, f"firewall rule table does not parse: {error}"))
    return problems


def _check_permission_listing(source: dict[str, Any], source_index: int) -> list[Problem]:
    problems: list[Problem] = []
    for block_index, block in enumerate(source.get("blocks", [])):
        for line_index, (_, line) in enumerate(_source_lines({"blocks": [block]})):
            try:
                permissions.decode(line.split()[0])
            except ValueError as error:
                problems.append(
                    (
                        f"sources[{source_index}].blocks[{block_index}].lines[{line_index}]",
                        f"permission listing does not parse: {error}",
                    )
                )
    return problems


def _check_sources(frq: dict[str, Any], *, fixture: bool) -> list[Problem]:
    problems: list[Problem] = []
    try:
        profile = None if fixture else _load_log_profile()
    except (LoadError, KeyError, TypeError, ValueError, re.error) as error:
        return [("sources", f"cannot load log patterns from {CALIBRATION}: {error}")]
    for index, source in enumerate(frq.get("sources", [])):
        where = f"sources[{index}].blocks"
        problems += blocks.check_blocks(source.get("blocks"), where, None)
        problems += blocks.check_unique_rows(source.get("blocks"), where)
        problems += _check_log(source, index, profile)
        if source.get("kind") == "table":
            problems += _check_firewall_tables(source, index)
        if _is_permission_source(source):
            problems += _check_permission_listing(source, index)
    return problems


def _source_by_id(frq: dict[str, Any], source_id: Any) -> dict[str, Any] | None:
    return next((s for s in frq.get("sources", []) if s.get("id") == source_id), None)


def _verify_firewall(source: dict[str, Any], verification: dict[str, Any]) -> list[str]:
    tables = [t for t in _table_blocks(source) if firewall.is_rule_header(t.get("columns", []))]
    if not tables:
        return [f"source {source['id']} holds no firewall rule table"]
    packet_text = verification.get("packet")
    if not packet_text:
        return ["a firewall verification names no `packet`"]
    wanted = str(verification.get("expect", "")).strip().lower()
    if wanted not in {"allow", "deny"}:
        return [f"expect must be `allow` or `deny`, got {verification.get('expect')!r}"]
    try:
        rules = firewall.parse_rule_table(tables[0]["columns"], tables[0].get("rows", []))
        verdict = firewall.evaluate(rules, firewall.parse_packet(str(packet_text), whole=True))
    except ValueError as error:
        return [f"cannot recompute the firewall verdict: {error}"]
    if verdict.action != wanted:
        where = "the implicit final decision" if verdict.implicit else f"rule {verdict.rule.number}"
        return [f"expected {wanted} but the table gives {verdict.action} ({where})"]
    return []


def _verify_chmod(
    source: dict[str, Any], verification: dict[str, Any], response: str | None
) -> list[str]:
    file_name = verification.get("file")
    command = str(verification.get("command", ""))
    if not file_name or not command:
        return ["a chmod verification names no `file` or no `command`"]
    listings = [line for _, line in _source_lines(source) if line.split()[-1:] == [str(file_name)]]
    if len(listings) != 1:
        return [
            f"source {source['id']} must list file {file_name!r} exactly once, not {len(listings)}"
        ]
    try:
        decoded = permissions.decode(listings[0].split()[0])
        declared = find_command(command)
        if (
            command[: declared.span.start].strip()
            or command[declared.span.stop :].strip() != file_name
        ):
            raise ValueError(f"command {command!r} does not name file {file_name!r}")
        spec = declared.spec
        if response is not None:
            printed = find_command(response)
            prefix = response[printed.span.start : printed.span.stop]
            target = response[printed.span.stop :]
            if prefix.split() != command[: declared.span.stop].split() or not re.match(
                rf"[ \t]+{re.escape(file_name)}(?=[`'\".,;:!?)]*(?:\s|$))", target
            ):
                return [f"Write model_response must give the verification command {command!r}"]
            spec = printed.spec
        expected = permissions.parse_mode_text(str(verification.get("expect", "")))
        result = permissions.chmod(decoded.mode, spec, is_dir=decoded.file_type == "d")
    except ValueError as error:
        return [f"cannot recompute the chmod result: {error}"]
    if result.bits != expected.bits:
        return [
            f"`chmod {spec}` on {listings[0].split()[0]} gives {result.symbolic()[1:]} "
            f"({result.octal}), not the stated {verification.get('expect')!r}"
        ]
    return []


def _check_verification(
    frq: dict[str, Any], part: dict[str, Any], label: str
) -> tuple[list[Problem], str | None]:
    """Run the part's verification. Returns the problems and the id of the criterion that a
    passing script verified (None when nothing ran or it failed)."""
    verification = part.get("verification") or {}
    if verification.get("kind") != "computed":
        return [], None
    field = f"{label}.verification"
    hook = verification.get("hook")
    if hook not in FRQ_HOOKS:
        return [
            (
                f"{field}.hook",
                f"{hook!r} is not an FRQ verification hook (supported: {', '.join(FRQ_HOOKS)}); "
                "nothing would run it, so the part is not script-verified",
            )
        ], None
    criterion = verification.get("criterion")
    if criterion not in {rule.get("id") for rule in part.get("earn_rules", [])}:
        return [(f"{field}.criterion", f"{criterion!r} is not an earn rule of this part")], None
    source = _source_by_id(frq, verification.get("source"))
    if source is None:
        return [(f"{field}.source", f"source {verification.get('source')} does not exist")], None
    write = part.get("verb") == "Write"
    if hook == FIREWALL_HOOK:
        if write:
            return [(f"{field}.hook", f"a computed Write part needs {CHMOD_HOOK}")], None
        messages = _verify_firewall(source, verification)
    else:
        response = blocks_text(part.get("model_response")) if write else None
        messages = _verify_chmod(source, verification, response)
    if messages:
        return [(field, message) for message in messages], None
    return [], str(criterion)


def _check_write_commands(text: str, label: str) -> list[Problem]:
    """A Write part's model response holds a chmod command that the permission helper parses."""
    starts = [match.start() for match in re.finditer(r"\bchmod\b", text)]
    if not starts:
        return [(f"{label}.model_response", "Write response must contain a chmod command")]
    problems: list[Problem] = []
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(text)
        try:
            spec = find_command(text[start:end]).spec
            permissions.chmod(permissions.Mode(0), spec)
        except ValueError as error:
            problems.append((f"{label}.model_response", f"chmod command does not parse: {error}"))
    return problems


def _cited_rows(text: str) -> list[int]:
    return [
        int(number)
        for match in _ROW_CITATION.finditer(text)
        for number in _NUMBER.findall(match.group(1))
    ]


def _check_citations(frq: dict[str, Any], part: dict[str, Any], label: str) -> list[Problem]:
    problems: list[Problem] = []
    for evidence_index, evidence in enumerate(part.get("evidence_rows", [])):
        source = _source_by_id(frq, evidence.get("source"))
        if source is None or evidence.get("row") not in _source_rows(source):
            problems.append(
                (
                    f"{label}.evidence_rows[{evidence_index}]",
                    f"row {evidence.get('row')} does not exist in source {evidence.get('source')}",
                )
            )
    fields = {
        "model_response": blocks_text(part.get("model_response", [])),
        "earn_examples": _examples_text(part.get("earn_examples")),
        "no_earn_examples": _examples_text(part.get("no_earn_examples")),
        "notes": inline_text(part.get("notes") or ""),
    }
    for name, text in fields.items():
        part_sources = [f"S{x}" for x in _SOURCE_ID.findall(text)]
        for match in _ROW_CITATION.finditer(text):
            nearby = text[max(0, match.start() - 20) : match.end() + 20]
            ids = [f"S{x}" for x in _SOURCE_ID.findall(nearby)] or part_sources
            candidates = [s for s in frq.get("sources", []) if not ids or s.get("id") in ids]
            for number in _cited_rows(match.group(0)):
                if not any(number in _source_rows(source) for source in candidates):
                    where = f" in {', '.join(ids)}" if ids else ""
                    problems.append(
                        (
                            f"{label}.{name}",
                            f"cited row {number} does not exist{where or ' in any source'}",
                        )
                    )
    return problems


def frq_problems(frq: dict[str, Any], *, path: Path | None = None) -> tuple[list[Problem], int]:
    """Deterministic FRQ defects as (field path, message) pairs, and the number of criteria a
    passing script verified. Records without a path get all production checks."""
    exam = frq.get("exam")
    fixture = (
        path is not None
        and exam in ISO_FIXTURES
        and path.absolute() == path.resolve() == FIXTURE_ROOT / exam / "frq.yaml"
    )
    partial = fixture and exam in PARTIAL_FIXTURES
    problems: list[Problem] = []
    seen: set[str] = set()
    verified: set[tuple[int, str]] = set()
    for part_index, part in enumerate(frq.get("parts", [])):
        label = f"parts[{part_index}] ({part.get('part', '?')}{part.get('sub') or ''})"
        seen.add(part.get("part"))
        if part.get("verb") not in ALLOWED_VERBS:
            problems.append((f"{label}.verb", f"{part.get('verb')!r} is not an allowed task verb"))
        if not partial and not _skill_in_scope(part.get("skill")):
            problems.append((f"{label}.skill", "assessed skills must be in categories 2 or 3"))
        if len(part.get("earn_rules", [])) + len(part.get("earn_examples", [])) < 2:
            problems.append(
                (f"{label}.earn_rules", "at least two earn rules or examples are required")
            )
        if len(part.get("no_earn_rules", [])) + len(part.get("no_earn_examples", [])) < 2:
            problems.append(
                (f"{label}.no_earn_rules", "at least two no-earn rules or examples are required")
            )
        for rule_index, rule in enumerate(part.get("earn_rules", [])):
            if rule.get("points") != 1:
                problems.append(
                    (
                        f"{label}.earn_rules[{rule_index}].points",
                        "each criterion must be worth 1 point",
                    )
                )
        if not part.get("model_response"):
            problems.append((f"{label}.model_response", "every criterion needs a model response"))
        problems += _check_citations(frq, part, label)
        if part.get("verb") == "Write":
            problems += _check_write_commands(blocks_text(part.get("model_response", [])), label)
        found, criterion = _check_verification(frq, part, label)
        problems += found
        if criterion is not None:
            verified.add((part_index, criterion))
    points = sum(
        rule.get("points", 0)
        for part in frq.get("parts", [])
        for rule in part.get("earn_rules", [])
    )
    if not partial and points != 14:
        problems.append(("parts", f"criteria total {points}; expected 14"))
    if not partial and seen != set("ABCDE"):
        problems.append(
            ("parts", f"part letters must be exactly A-E, got {''.join(sorted(map(str, seen)))}")
        )
    if not partial:
        for skill_index, skill in enumerate(frq.get("assessed_skills", [])):
            if not _skill_in_scope(skill):
                problems.append(
                    (
                        f"assessed_skills[{skill_index}]",
                        f"{skill} is outside skill categories 2 and 3",
                    )
                )
    problems += _check_sources(frq, fixture=fixture)
    return problems, len(verified)


def _skill_in_scope(skill: Any) -> bool:
    head = str(skill).split(".")[0]
    return head.isdigit() and 2 <= int(head) <= 3


def check_file(path: Path) -> tuple[list[str], int, int]:
    """(error lines, script-verified criteria, judgment-only criteria)."""
    try:
        frq = load_yaml(path)
    except LoadError as error:
        return [str(error)], 0, 0
    schema_problems = schema_errors("frq", frq)
    if schema_problems:
        return [f"{path}: {field}: {message}" for field, message in schema_problems], 0, 0
    problems, script_verified = frq_problems(frq, path=path)
    errors = [f"{path}: {field}: {message}" for field, message in problems]
    criterion_count = sum(len(part.get("earn_rules", [])) for part in frq["parts"])
    return errors, script_verified, criterion_count - script_verified


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy frq check")
    parser.add_argument("path", type=Path, nargs="?")
    parser.add_argument("--all", action="store_true", help="check every exams/**/frq.yaml")
    args = parser.parse_args(argv)
    if args.all:
        paths = sorted(Path("exams").rglob("frq.yaml"))
        if not paths:
            parser.error("no frq.yaml found under exams/")
    elif args.path is None:
        parser.error("provide a file path or --all")
    else:
        paths = [args.path]
    failed = False
    for path in paths:
        errors, script_verified, judgment_only = check_file(path)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            failed = True
        else:
            print(
                f"{path}: FRQ passes; {script_verified} script-verified, "
                f"{judgment_only} judgment-only"
            )
    return int(failed)


def gate_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy frq gate")
    parser.parse_args(argv)
    return main(["--all"])
