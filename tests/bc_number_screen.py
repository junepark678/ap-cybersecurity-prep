"""A descriptive screen for numbers shared between BC item answers and prompts.

Run ``PYTHONPATH=tools:tests uv run --offline python tests/bc_number_screen.py bc-2``
to print tab-separated ``source, related item, shared values`` rows. A match is only a
prompt for review. The screen covers the target form and all earlier forms.
"""

from __future__ import annotations

import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections.abc import Iterable
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy.yamlio import load_yaml

ITEMS_ROOT = Path("items/calculus-bc")
NUMBER = re.compile(r"(?<![\d.])[-+]?\d+(?:\.\d+)?(?!\d|\.\d)")
FRACTION = re.compile(r"\(?\s*([-+]?\d+(?:\.\d+)?)\s*\)?\s*/\s*\(?\s*(\d+(?:\.\d+)?)\s*\)?")
WORDS = {
    word: str(value)
    for value, word in enumerate(
        ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
    )
}


def normalize(text: str) -> str:
    """Normalize common Unicode, prose-number, and TeX fraction spellings."""
    text = unicodedata.normalize("NFKC", text).replace("−", "-").replace("–", "-")
    text = text.replace(r"\,", "")
    text = re.sub(r"([+-])\s+(?=\d)", r"\1", text)
    text = re.sub(
        r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten)\b",
        lambda match: WORDS[match.group().lower()],
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"\\(?:d?frac)\s*\{([^{}]+)\}\s*\{([^{}]+)\}", r"(\1)/(\2)", text)
    return re.sub(r"\\(?:d?frac)\s*(\d)(\d)", r"(\1)/(\2)", text)


def numbers(text: str) -> set[Fraction]:
    """Return exact numeric values written in text, including simple fractions."""
    normalized = normalize(text)
    values = {Fraction(match.group()) for match in NUMBER.finditer(normalized)}
    values.update(
        Fraction(top) / Fraction(bottom)
        for top, bottom in FRACTION.findall(normalized)
        if Fraction(bottom) != 0
    )
    return values


def block_text(value: Any) -> str:
    """Flatten student-facing item content while omitting structural type labels."""
    if isinstance(value, dict):
        return " ".join(block_text(child) for key, child in value.items() if key != "type")
    if isinstance(value, list):
        return " ".join(block_text(child) for child in value)
    return str(value) if value is not None else ""


def visible_svg_text(path: Path) -> str:
    """Read visible SVG text nodes for inclusion in the student prompt description."""
    root = ET.parse(path).getroot()
    return " ".join(
        "".join(element.itertext())
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "text"
    )


def item_rows(form_numbers: Iterable[int] = range(1, 6)) -> dict[str, dict[str, Any]]:
    """Load form items and their parts using repository paths and the strict YAML loader."""
    rows: dict[str, dict[str, Any]] = {}
    for form in form_numbers:
        directory = ITEMS_ROOT / f"bc-{form}"
        if not directory.exists():
            continue
        for path in sorted(directory.glob("bc-*.yaml")):
            item = load_yaml(path)
            figure = item.get("figure") or {}
            shared = " ".join(
                filter(
                    None,
                    (
                        block_text(item.get("stem")),
                        str(figure.get("alt", "")),
                        str(figure.get("long_description", "")),
                        visible_svg_text(path.parent / figure["svg"]) if figure.get("svg") else "",
                    ),
                )
            )
            parts = item.get("parts")
            if parts:
                for part in parts:
                    item_id = f"{item['id']}/{part['part']}"
                    answer = block_text(part.get("answer"))
                    rows[item_id] = {
                        "text": f"{shared} {block_text(part.get('stem'))}",
                        "answer": answer,
                        "form": form,
                    }
            else:
                answer = block_text(item.get("options", {}).get(item.get("key"), ""))
                rows[item["id"]] = {"text": shared, "answer": answer, "form": form}
    return rows


def matches(target_form: int) -> list[tuple[str, str, str]]:
    """Return ordered answer-to-prompt number overlaps involving the target form."""
    rows = item_rows(range(1, target_form + 1))
    prompts = {key: {abs(value) for value in numbers(row["text"])} for key, row in rows.items()}
    result = []
    for source_id, source in rows.items():
        answer_numbers = {abs(value) for value in numbers(source["answer"])}
        if not answer_numbers:
            continue
        for other_id, other in rows.items():
            if source_id == other_id:
                continue
            if source["form"] != target_form and other["form"] != target_form:
                continue
            shared = sorted(answer_numbers & prompts[other_id])
            if shared:
                result.append((source_id, other_id, " ".join(map(str, shared))))
    return result


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or not re.fullmatch(r"bc-[1-5]", args[0]):
        raise SystemExit("usage: bc_number_screen.py bc-1|bc-2|bc-3|bc-4|bc-5")
    form = int(args[0][3:])
    for row in matches(form):
        print("\t".join(row))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
