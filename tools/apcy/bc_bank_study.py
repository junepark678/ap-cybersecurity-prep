"""Crosswalk frozen BC exam tags to the offline study collection."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from apcy.bc_blueprint import BC_DIR, FORM_NAMES, load_form, load_strands
from apcy.study import _slug


def _headings(path: Path) -> list[str]:
    return re.findall(r"^## (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)


def study_map(root: Path) -> list[dict[str, Any]]:
    """Return deterministic strand rows, failing if a study source is not linked."""
    strands, errors = load_strands(root / BC_DIR / "strands.yaml")
    if errors or strands is None:
        raise ValueError("invalid BC strand index: " + "; ".join(map(str, errors)))

    forms = []
    for name in FORM_NAMES:
        form, errors = load_form(root / BC_DIR / f"{name}.yaml")
        if errors or form is None:
            raise ValueError(f"invalid frozen form {name}: " + "; ".join(map(str, errors)))
        forms.append(form)

    tagged: dict[str, list[str]] = {strand_id: [] for strand_id in strands}
    for form in forms:
        for slot in form.get("slots", []):
            strand_id = slot["strand"]
            if strand_id not in tagged:
                raise ValueError(f"{form['form']}: unknown strand {strand_id}")
            tagged[strand_id].append(slot["id"])
        for question in form.get("frq", []):
            for part in question["parts"]:
                strand_id = part["strand"]
                if strand_id not in tagged:
                    raise ValueError(f"{form['form']}: unknown strand {strand_id}")
                tagged[strand_id].append(f"{question['id']}/{part['part']}")

    rows = []
    for strand_id, strand in sorted(strands.items()):
        unit = strand["unit"]
        label = strand["label"]
        guide = Path("study-bc/guides") / f"unit-{unit}.md"
        practice = Path("study-bc/practice") / f"unit-{unit}.md"
        answers = Path("study-bc/answers") / f"unit-{unit}.md"
        if any(_headings(root / path).count(label) != 1 for path in (guide, practice, answers)):
            raise ValueError(
                f"{strand_id}: missing or duplicate guide/practice/answer heading {label!r}"
            )

        practice_text = (root / practice).read_text(encoding="utf-8")
        marker = f"## {label}\n"
        section = practice_text.split(marker, 1)[1].split("\n## ", 1)[0]
        lab_match = re.search(r"^\*\*Calculator lab — (.+?)\*\*$", section, re.MULTILINE)
        refs = Path("study-bc/reference") / f"unit-{unit}.md"
        if not (root / refs).is_file():
            raise ValueError(f"{strand_id}: missing unit reference {refs}")
        rows.append(
            {
                "strand_id": strand_id,
                "unit": unit,
                "label": label,
                "unit_reference": refs.as_posix(),
                "guide": {"path": guide.as_posix(), "section": label, "anchor": _slug(label)},
                "practice": {"path": practice.as_posix(), "section": label, "anchor": _slug(label)},
                "answers": answers.as_posix(),
                "calculator_lab": lab_match.group(1) if lab_match else None,
                "exam_items": sorted(tagged[strand_id]),
            }
        )
    return rows
