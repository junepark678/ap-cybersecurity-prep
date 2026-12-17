"""Mechanical checks for fixture-backed free-response records."""

from __future__ import annotations

import argparse
import ipaddress
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from apcy import blocks
from apcy.schemas import schema_errors
from apcy.yamlio import LoadError, load_yaml

ALLOWED_VERBS = {"Identify", "Explain", "Describe", "Determine", "Write"}
# fx-mini is an intentionally incomplete contract sample (A/B only), not a scored exam FRQ.
PARTIAL_FIXTURES = {"fx-mini"}
_ROW_CITATION = re.compile(r"\brow\s+(\d+)\b", re.IGNORECASE)
_SOURCE_ID = re.compile(r"\bS([1-9][0-9]?)\b")
_PORT = re.compile(r"\b(?:port|dport|sport)=?(\d+)\b", re.IGNORECASE)
_IP = re.compile(
    r"(?<![\w.:])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])"
    r"|(?<![\w:])[0-9a-fA-F]*:[0-9a-fA-F:]+(?![\w:])"
)
_COMMAND = re.compile(r"(?m)(?:^|[\s`])(?:\$\s*)?chmod\s+(\S+)\s+(\S+)")

# Local placeholder fixtures use an ISO timestamp and made-up daemon messages. A future
# calibration profile can supply the same {name: compiled-regex} interface.
FIXTURE_LOG_PROFILE = {
    "authentication": re.compile(r"\b(?:sshd|sudo|su|login|passwd|authentication|auth)\b", re.I),
    "web access": re.compile(r"\b(?:GET|POST|PUT|DELETE|HEAD)\s+\S+\s+HTTP/\d", re.I),
    "firewall": re.compile(r"\b(?:firewall|UFW|ALLOW|BLOCK|DENY)\b", re.I),
    "system": re.compile(r"^\d{4}-\d\d-\d\dT\S+\s+\S+\s+\S+\[\d+\]:\s+.+$"),
}


def _optional_helpers() -> tuple[Any, Any, Any]:
    """Load the A0.5 pure helpers when present; the base A0.5 commit is not merged yet."""
    try:
        from apcy.verify.helpers import addresses, firewall, permissions
    except ImportError:
        return None, None, None
    return addresses, firewall, permissions


def helper_availability() -> bool:
    return _optional_helpers()[0] is not None


def _plain_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(_plain_text(item) for item in value)
    if isinstance(value, dict):
        if "text" in value:
            return _plain_text(value["text"])
        return " ".join(_plain_text(item) for item in value.values())
    return ""


def _response_text(blocks_value: Any) -> str:
    pieces: list[str] = []
    for _, block in blocks.iter_blocks(blocks_value, "model_response"):
        if block.get("type") in {"paragraph", "code", "log", "table"}:
            pieces.append(_plain_text(block.get("text", "")))
    return "\n".join(pieces)


def _examples_text(examples: Any) -> str:
    return "\n".join(_plain_text(example) for example in examples or [])


def _source_rows(source: dict[str, Any]) -> set[int]:
    return set(blocks.row_numbers(source.get("blocks")))


def _check_log(
    source: dict[str, Any], source_index: int, helpers: tuple[Any, Any, Any]
) -> list[tuple[str, str]]:
    problems: list[tuple[str, str]] = []
    addresses, _, _ = helpers
    for block_index, block in enumerate(source.get("blocks", [])):
        if block.get("type") != "log":
            continue
        prior: datetime | None = None
        for row_index, row in enumerate(block.get("rows", [])):
            field = f"sources[{source_index}].blocks[{block_index}].rows[{row_index}]"
            text = str(row.get("text", ""))
            stamp = text.split(maxsplit=1)[0]
            try:
                current = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            except ValueError:
                problems.append((f"{field}.text", "timestamp is not ISO 8601"))
                current = None
            if current is not None and prior is not None and current < prior:
                problems.append((f"{field}.text", "timestamp decreases from the previous row"))
            if current is not None:
                prior = current
            for match in _PORT.finditer(text):
                port = int(match.group(1))
                if not 1 <= port <= 65535:
                    problems.append((f"{field}.text", f"port {port} is outside 1–65535"))
            for match in _IP.finditer(text):
                try:
                    if addresses is None:
                        ipaddress.ip_address(match.group(0))
                    else:
                        addresses.parse_address(match.group(0))
                except ValueError as error:
                    problems.append(
                        (f"{field}.text", f"invalid address {match.group(0)!r}: {error}")
                    )
            family = next(
                (name for name, pattern in FIXTURE_LOG_PROFILE.items() if pattern.search(text)),
                None,
            )
            if family is None:
                problems.append(
                    (f"{field}.text", "row does not match a fixture log-family pattern")
                )
    return problems


def _table_block(source: dict[str, Any]) -> dict[str, Any] | None:
    return next((b for b in source.get("blocks", []) if b.get("type") == "table"), None)


def _check_sources(frq: dict[str, Any], helpers: tuple[Any, Any, Any]) -> list[tuple[str, str]]:
    problems: list[tuple[str, str]] = []
    _, firewall, permissions = helpers
    for index, source in enumerate(frq.get("sources", [])):
        kind = source.get("kind")
        if kind == "log":
            problems += _check_log(source, index, helpers)
        elif kind == "table" and firewall is not None:
            table = _table_block(source)
            columns = (
                {str(column).strip().lower() for column in table.get("columns", [])}
                if table
                else set()
            )
            firewall_like = (
                {"action", "direction", "protocol", "port"} <= columns
                and bool(columns & {"rule", "rule #", "rule number", "#", "no", "no."})
                and bool(columns & {"source", "source address", "src"})
            )
            if table and ("firewall" in str(source.get("title", "")).lower() or firewall_like):
                try:
                    firewall.parse_rule_table(table.get("columns", []), table.get("rows", []))
                except (ValueError, TypeError, IndexError) as error:
                    problems.append((f"sources[{index}].blocks", f"firewall table: {error}"))
        elif permissions is not None and (
            "permission" in str(source.get("title", "")).lower()
            or "permission" in str(source.get("id", "")).lower()
        ):
            for block_index, block in enumerate(source.get("blocks", [])):
                if block.get("type") not in {"code", "log"}:
                    continue
                lines = (
                    _plain_text(block.get("text", ""))
                    if block.get("type") == "code"
                    else "\n".join(r.get("text", "") for r in block.get("rows", []))
                )
                for line_index, line in enumerate(lines.splitlines()):
                    try:
                        permissions.decode(line.strip().split()[0])
                    except (ValueError, IndexError) as error:
                        problems.append(
                            (
                                f"sources[{index}].blocks[{block_index}].lines[{line_index}]",
                                f"permission listing: {error}",
                            )
                        )

    for part_index, part in enumerate(frq.get("parts", [])):
        verification_value = part.get("verification", "")
        verification = (
            verification_value.get("hook", "")
            if isinstance(verification_value, dict)
            else str(verification_value)
        )
        for match in re.finditer(
            r"(?i)packet\s*[:=]?\s*(.+?)\s*(?:=>|verdict\s*[:=])\s*(allow|deny|blocked?)\b",
            verification,
        ):
            packet_text, expected = match.groups()
            source = next((s for s in frq.get("sources", []) if s.get("kind") == "table"), None)
            if source and firewall is not None:
                try:
                    table = _table_block(source)
                    rules = firewall.parse_rule_table(
                        table.get("columns", []), table.get("rows", [])
                    )
                    packet = firewall.parse_packet(packet_text)
                    verdict = firewall.evaluate(rules, packet)
                    wanted = "allow" if expected.lower() == "allow" else "deny"
                    if verdict.action != wanted:
                        problems.append(
                            (
                                f"parts[{part_index}].verification",
                                f"expected {wanted}, table gives {verdict.action}",
                            )
                        )
                except (ValueError, TypeError, IndexError) as error:
                    problems.append(
                        (
                            f"parts[{part_index}].verification",
                            f"cannot verify firewall packet: {error}",
                        )
                    )
        for match in re.finditer(
            r"(?i)file\s*[:=]\s*(\S+)\s+chmod\s+(\S+)\s+=>\s*(\S+)", verification
        ):
            _, command_mode, expected = match.groups()
            source = next(
                (
                    s
                    for s in frq.get("sources", [])
                    if "permission" in str(s.get("title", "")).lower()
                    or "permission" in str(s.get("id", "")).lower()
                ),
                None,
            )
            if source and permissions is not None:
                listing = next(
                    (
                        line
                        for b in source.get("blocks", [])
                        for line in _plain_text(b.get("text", "")).splitlines()
                        if line.strip()
                    ),
                    None,
                )
                try:
                    initial = permissions.decode(listing.split()[0]).mode
                    actual = permissions.chmod(initial, command_mode).symbolic()[1:]
                    if actual != expected:
                        problems.append(
                            (
                                f"parts[{part_index}].verification",
                                f"chmod gives {actual}, expected {expected}",
                            )
                        )
                except (ValueError, AttributeError, IndexError) as error:
                    problems.append(
                        (
                            f"parts[{part_index}].verification",
                            f"cannot verify chmod result: {error}",
                        )
                    )
    return problems


def frq_problems(
    frq: dict[str, Any], helpers: tuple[Any, Any, Any] | None = None
) -> list[tuple[str, str]]:
    """Return deterministic FRQ defects as (field path, message) pairs."""
    problems: list[tuple[str, str]] = []
    partial_fixture = frq.get("exam") in PARTIAL_FIXTURES
    seen: set[str] = set()
    for part_index, part in enumerate(frq.get("parts", [])):
        label = f"parts[{part_index}] ({part.get('part', '?')}{part.get('sub') or ''})"
        letter = part.get("part")
        seen.add(letter)
        if part.get("verb") not in ALLOWED_VERBS:
            problems.append((f"{label}.verb", f"{part.get('verb')!r} is not an allowed task verb"))
        category = int(str(part.get("skill", "0")).split(".")[0] or 0)
        if not partial_fixture and not 2 <= category <= 3:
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
        text = _response_text(part.get("model_response", []))
        cited_text = (
            text
            + "\n"
            + _examples_text(part.get("earn_examples"))
            + "\n"
            + _examples_text(part.get("no_earn_examples"))
        )
        cite_sources = [f"S{x}" for x in _SOURCE_ID.findall(cited_text)]
        for evidence_index, evidence in enumerate(part.get("evidence_rows", [])):
            source = next(
                (s for s in frq.get("sources", []) if s.get("id") == evidence.get("source")), None
            )
            if source is None or evidence.get("row") not in _source_rows(source):
                problems.append(
                    (
                        f"{label}.evidence_rows[{evidence_index}]",
                        f"row {evidence.get('row')} does not exist in "
                        f"source {evidence.get('source')}",
                    )
                )
        for row_match in _ROW_CITATION.finditer(cited_text):
            number = int(row_match.group(1))
            nearby = cited_text[max(0, row_match.start() - 20) : row_match.end() + 20]
            ids = [f"S{x}" for x in _SOURCE_ID.findall(nearby)] or cite_sources
            candidate_sources = [s for s in frq.get("sources", []) if not ids or s.get("id") in ids]
            if not any(number in _source_rows(source) for source in candidate_sources):
                problems.append(
                    (
                        f"{label}.model_response",
                        f"cited row {number} does not exist in the named source",
                    )
                )
        if part.get("verb") == "Write":
            commands = _COMMAND.findall(text)
            if not commands:
                problems.append(
                    (f"{label}.model_response", "Write response must contain a chmod command")
                )
            else:
                _, _, permissions = helpers or _optional_helpers()
                if permissions is not None:
                    for mode, _filename in commands:
                        try:
                            permissions.chmod(permissions.Mode(0), mode)
                        except ValueError as error:
                            problems.append(
                                (
                                    f"{label}.model_response",
                                    f"chmod command does not parse: {error}",
                                )
                            )
    points = sum(
        rule.get("points", 0)
        for part in frq.get("parts", [])
        for rule in part.get("earn_rules", [])
    )
    if not partial_fixture and points != 14:
        problems.append(("parts", f"criteria total {points}; expected 14"))
    if not partial_fixture and seen != set("ABCDE"):
        problems.append(("parts", f"part letters must be exactly A–E, got {''.join(sorted(seen))}"))
    problems += _check_sources(frq, helpers or _optional_helpers())
    return problems


def check_file(path: Path) -> tuple[list[str], int, int]:
    try:
        frq = load_yaml(path)
    except LoadError as error:
        return [str(error)], 0, 0
    schema_problems = schema_errors("frq", frq)
    errors = [f"{path}: {field}: {message}" for field, message in schema_problems]
    if schema_problems:
        return errors, 0, 0
    problems = frq_problems(frq)
    errors.extend(f"{path}: {field}: {message}" for field, message in problems)
    script_verified = sum(
        len(part.get("earn_rules", []))
        for part in frq["parts"]
        if part.get("verification", {}).get("kind") == "computed"
    )
    criterion_count = sum(len(part.get("earn_rules", [])) for part in frq["parts"])
    judgment_only = criterion_count - script_verified
    return errors, script_verified, judgment_only


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy frq check")
    parser.add_argument("path", type=Path, nargs="?")
    parser.add_argument("--all", action="store_true", help="check every exams/**/frq.yaml")
    args = parser.parse_args(argv)
    paths = sorted(Path("exams").rglob("frq.yaml")) if args.all else [args.path]
    if not paths or paths == [None]:
        parser.error("provide a file path or --all")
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
    if not helper_availability():
        print("A0.5 helpers unavailable; helper-backed source checks deferred", file=sys.stderr)
    return int(failed)


def gate_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy frq gate")
    parser.parse_args(argv)
    return main(["--all"])
