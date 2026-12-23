"""Validation of BC draft review provenance and current approvals."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

import yaml
from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode

from apcy.yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[2]

def review_digest(data: Any) -> str:
    return hashlib.sha256(yaml.safe_dump(data).encode()).hexdigest()


def active_pass(report: str, key: str, digest: str) -> bool:
    """Read a top-level verdict and its immediately following current-hash line."""
    blocks = SyntaxTreeNode(MarkdownIt().parse(report)).children

    def visible(block: SyntaxTreeNode) -> str:
        pieces = []
        for node in block.walk():
            if node.type in {"softbreak", "hardbreak"}:
                break
            if node.type in {"text", "code_inline"}:
                pieces.append(node.content)
        return "".join(pieces)

    matches = [
        (i, visible(block))
        for i, block in enumerate(blocks)
        if block.type == "heading" and visible(block).startswith(key + " ")
    ]
    if len(matches) != 1:
        return False
    index, title = matches[0]
    if title != f"{key} — PASS" or index + 1 >= len(blocks):
        return False
    paragraph = blocks[index + 1]
    if paragraph.type != "paragraph":
        return False
    return bool(
        re.match(
            r"Current (?:digest|(?:item )?hash)(?: \([0-9a-f]+\))?:? " + digest + r"\b",
            visible(paragraph),
        )
    )


def check_draft_reviews(ledger: dict[str, Any], hashes: dict[str, str], root: Path = ROOT) -> None:
    """Verify original inventories and require a scoped approval for every replacement."""
    form = ledger["form"]
    events = [e for e in ledger["events"] if e["phase"] == "draft"]
    if form not in {"bc-3", "bc-5"}:
        if any(e["source_sha256"] != review_digest(hashes) for e in events):
            raise ValueError("cannot carry a later or stale review into this draft")
        return

    archive = load_yaml(root / "reviews/calculus-bc/batch/replacements.yaml")[form]
    scopes = archive["replacements"]
    original = [e for e in events if e["id"] not in scopes]
    if review_digest(original) != archive["baseline_events_sha256"]:
        raise ValueError(f"{form}: changed historical draft events")
    updates = [e for e in events if e["id"] in scopes]
    if [e["id"] for e in updates] != list(scopes) or events != original + updates:
        raise ValueError(f"{form}: missing, repeated or out-of-order replacement review")

    baseline = hashes.copy()
    rows = {r["item"] + ("/" + r["part"] if "part" in r else ""): r for r in ledger["rows"]}
    for event in updates:
        scope = scopes[event["id"]]
        if not scope or event["verdict"] != "pass":
            raise ValueError(f"{event['id']}: missing replacement approval")
        report = (root / event["report"]).read_text(encoding="utf-8")
        for key, previous in scope.items():
            if key not in hashes or key not in rows or previous == hashes[key]:
                raise ValueError(f"{key}: invalid replacement scope")
            if baseline[key] != hashes[key]:
                raise ValueError(f"{key}: overlapping replacement reviews")
            baseline[key] = previous
            # A report can include superseded decisions and earlier hashes.
            if not active_pass(report, key, hashes[key]):
                raise ValueError(f"{key}: no current pass in {event['report']}")
            ruling = rows[key]["adjudication"]
            if ruling and ruling["by"] != [event["reviewer"]["model"]]:
                raise ValueError(f"{key}: reviewer differs from the adjudication")
        if event["source_sha256"] != review_digest({k: hashes[k] for k in scope}):
            raise ValueError(f"{event['id']}: stale replacement review")
    if any(e["source_sha256"] != review_digest(baseline) for e in original):
        raise ValueError(f"{form}: stale review of the baseline inventory")
