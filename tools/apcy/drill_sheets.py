"""Deterministic student worksheets and separate answers for topic drills."""

from __future__ import annotations

import re
import sys
from html import escape
from typing import Any

from apcy.content_lint import ConfigError
from apcy.drill_bank import ROOT, SHEETS
from apcy.drill_checks import check_isolation, check_plans
from apcy.validate import Report, validate_drills
from apcy.yamlio import LoadError


def _text(value: str) -> str:
    return escape(value, quote=False).replace("\n", "<br>")


def _inline(value: Any) -> str:
    """Inside an HTML block, so literal Markdown in a question stays literal."""
    if isinstance(value, str):
        return _text(value)
    if isinstance(value, list):
        return "".join(map(_inline, value))
    tag, text = next(iter(value.items()))
    return f"<{tag}>{_text(text)}</{tag}>"


def _literal(text: str, lang: str = "text") -> str:
    # A closing fence in a printed message must stay inside the example.
    fence = "~" * max(3, 1 + max(map(len, re.findall("~+", text)), default=0))
    newline = "" if text.endswith("\n") else "\n"
    return f"{fence}{lang}\n{text}{newline}{fence}"


def _table(block: dict[str, Any]) -> str:
    def row(cells: list[Any], tag: str) -> str:
        return "<tr>" + "".join(f"<{tag}>{_inline(c)}</{tag}>" for c in cells) + "</tr>"

    numbered = block.get("row_numbers")
    header = (["Row"] if numbered else []) + block["columns"]
    lines = ["<table>", "<thead>" + row(header, "th") + "</thead>", "<tbody>"]
    for n, cells in enumerate(block["rows"], block.get("first_row", 1)):
        lines.append(row(([str(n)] if numbered else []) + cells, "td"))
    return "\n".join([*lines, "</tbody>", "</table>"])


def _blocks(blocks: list[dict[str, Any]], label: str = "") -> str:
    lines = []
    prefix = f"<strong>{label}.</strong> " if label else ""
    for block in blocks:
        kind = block["type"]
        if prefix and kind != "paragraph":
            lines.append(f"<p>{prefix}</p>")
            prefix = ""
        if "caption" in block:
            lines.append(f"<p><em>{_inline(block['caption'])}</em></p>")
        if kind == "paragraph":
            lines.append(f"<p>{prefix}{_inline(block['text'])}</p>")
            prefix = ""
        elif kind == "list":
            tag = "ol" if block["style"] == "ordered" else "ul"
            entries = "\n".join(f"<li>{_inline(entry)}</li>" for entry in block["items"])
            lines.append(f"<{tag}>\n{entries}\n</{tag}>")
        elif kind == "code":
            lines.append(_literal(block["text"], block.get("lang", "text")))
        elif kind == "log":
            lines.append(_literal("\n".join(f"{r['n']}  {r['text']}" for r in block["rows"])))
        elif kind == "table":
            lines.append(_table(block))
        elif kind == "figure":
            lines.append(f'<p><img src="{block["src"]}" alt="{escape(block["alt"])}"></p>')
        elif kind == "message":
            headers = "<br>".join(
                f"{_text(h['name'])}: {_text(h['value'])}" for h in block["headers"]
            )
            lines.extend([f"<p>{headers}</p>", _blocks(block["body"])])
        elif kind == "excerpt":
            lines.append(f"<p><strong>{_text(block['title'])}</strong></p>")
            lines.append(_blocks(block["body"]))
        else:
            raise ValueError(f"unsupported block type: {kind}")
    return "\n\n".join(lines)


def _worksheet(items: list[dict[str, Any]]) -> str:
    lines = [f"# Topic {items[0]['topic']} practice", "Choose one answer for each question."]
    for item in items:
        lines.append(f"## Question {item['number']}")
        if item["stimulus"]:
            lines.append(_blocks(item["stimulus"]["blocks"]))
        lines.append(_blocks(item["stem"]))
        lines.extend(_blocks(item["options"][letter], letter) for letter in "ABCD")
    return "\n\n".join(lines) + "\n"


def _answers(items: list[dict[str, Any]]) -> str:
    lines = [f"# Topic {items[0]['topic']} answers"]
    for item in items:
        lines.append(f"## Question {item['number']} • {item['key']}")
        lines.append(_blocks(item["explanation"]))
        for letter in "ABCD":
            evidence = _text(item["option_evidence"][letter])
            lines.append(f"<p><strong>{letter}.</strong> {evidence}</p>")
    return "\n\n".join(lines) + "\n"


def generate(check: bool) -> int:
    report = Report()
    try:
        topics = validate_drills(ROOT, report)
        if topics and not report.errors:
            check_plans(topics, report.errors)
            check_isolation(topics, report.errors)
        if not report.errors:
            for topic, records in topics.items():
                items = list(records.values())
                outputs = (_worksheet(items), _answers(items))
                for name, text in zip(SHEETS, outputs, strict=True):
                    path = topic / name
                    expected = text.encode("utf-8")
                    if check:
                        if not path.is_file() or path.read_bytes() != expected:
                            report.errors.append(f"{path}: missing or stale, run apcy study drills")
                    else:
                        path.write_bytes(expected)
    except (LoadError, OSError, ConfigError, ValueError) as exc:
        report.errors.append(str(exc))
    if report.errors:
        print("\n".join(report.errors), file=sys.stderr)
        return 1
    print(
        f"apcy study drills: {'checked' if check else 'generated'} {len(topics) * 2} sheets "
        f"for {len(topics)} topics ({len(report.checked)} items)"
    )
    return 0
