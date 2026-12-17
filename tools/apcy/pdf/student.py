"""Detect private record content in the extracted text of student PDFs."""

from __future__ import annotations

import re
from dataclasses import dataclass

from apcy.content_text import block_segments, collapse, frq_segments, scan_text
from apcy.pdf.blocks import Record

QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'})
STUDENT_DOCUMENTS = {"section-i", "section-ii", "answer-sheet"}
BUBBLES = re.compile(r"\b(\d+)[ \t]+A[ \t]+B[ \t]+C[ \t]+D\b")
KEY_PAIR = re.compile(r"Q?(\d{1,3})[.:]?[ \t]*([A-D])(?=\d|\b)")


@dataclass
class PrivateMaterial:
    snippets: dict[str, str]
    codes: set[str]
    keys: dict[int, str]

    @classmethod
    def from_records(cls, items: list[Record], scoring: Record) -> PrivateMaterial:
        snippets = {}
        codes = set(scoring["assessed_lo"] + scoring["assessed_skills"])

        def add(value: str, source: str, *, note: bool = False) -> None:
            value = collapse(scan_text(value).translate(QUOTES))
            # Short cells or examples often repeat words in the prompt.
            if value and (note or len(value) >= 16):
                snippets[value] = source

        for item in items:
            codes.update([item["lo"], item["skill"], *item["ek"]])
            for segment in block_segments(item["explanation"], "explanation"):
                add(segment.text, segment.field)
            for evidence in item["option_evidence"].values():
                add(evidence, "option evidence")
            if item.get("runner_up"):
                add(item["runner_up"]["why"], "runner-up rationale")
            if item.get("review_note"):
                add(item["review_note"], "review note", note=True)
        for part in scoring["parts"]:
            codes.update([part["skill"], *part["lo"]])
        # The scoring projection excludes the student prompts and sources.
        for segment in frq_segments(scoring):
            add(segment.text, segment.field, note=segment.field.endswith(".notes"))
        return cls(snippets, codes, {item["number"]: item["key"] for item in items})

    def check(self, content: str) -> None:
        found = []
        text = scan_text(content).translate(QUOTES)
        flat = collapse(text)
        joined = collapse(re.sub(r"-\n\s*|\s*→\s*", "", text))
        for snippet, source in self.snippets.items():
            if snippet in flat or snippet in joined:
                found.append(f"answer material ({source})")
        for code in sorted(self.codes):
            if re.search(rf"(?<![\w.]){re.escape(code)}(?!\w|\.\w)", text):
                found.append(f"alignment code {code}")
        if self._key_table(text):
            found.append("key table")
        if found:
            raise ValueError(", ".join(dict.fromkeys(found)))

    def _key_table(self, text: str) -> bool:
        if re.search(r"\bQuestion\s+Key\b", text, re.I):
            return True
        # Horizontal keys put question numbers above their corresponding letters.
        lines = [line.split() for line in text.splitlines() if line.strip()]
        for header, row in zip(lines, lines[1:], strict=False):
            numbers = [cell.strip(".:").removeprefix("Q") for cell in header]
            numbers = [int(n) for n in numbers if re.fullmatch(r"[0-9]{1,3}", n)]
            letters = [cell for cell in row if cell in {"A", "B", "C", "D"}]
            if len(set(numbers)) >= 3 and len(numbers) == len(letters):
                if all(self.keys.get(n) == key for n, key in zip(numbers, letters, strict=True)):
                    return True
        # Poppler can collapse an entire row into "1B2D3A". Also recognize
        # consecutive rows with extra columns, but not scattered stems like
        # "2 A packet arrives" or the four choices on an answer sheet.
        agreeing = set()
        for line in BUBBLES.sub("", text).splitlines():
            if not line.strip():
                continue
            pairs = KEY_PAIR.findall(line)
            if len(pairs) < 2 and not KEY_PAIR.match(line.lstrip()):
                agreeing.clear()
                continue
            agreeing.update(int(n) for n, key in pairs if self.keys.get(int(n)) == key)
            if len(agreeing) >= 3:
                return True
        return False


def check_sheet(content: str) -> None:
    if sorted(map(int, BUBBLES.findall(content))) != list(range(1, 61)):
        raise ValueError("expected 60 numbered rows of A B C D")
