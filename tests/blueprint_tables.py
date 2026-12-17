"""Refresh only the derived tables at the end of blueprints/README.md."""

import re
from collections import Counter
from itertools import combinations

from apcy import blueprint_constants as K
from apcy.blueprint import BLUEPRINT_DIR, FRAMEWORK_DIR, read_index
from apcy.keyrules import grid_distance
from apcy.yamlio import load_yaml

FORMS = {p.stem: load_yaml(p) for p in sorted(BLUEPRINT_DIR.glob("exam-*.yaml"))}
MARKER = "<!-- Derived by tests/blueprint_tables.py -->"


def report() -> str:
    index = read_index(FRAMEWORK_DIR)
    slots = [f["slots"] for f in FORMS.values()]
    distances = Counter(
        sum(a["fingerprint"][k] != b["fingerprint"][k] for k in K.FINGERPRINT_DISTANCE_FIELDS)
        for a, b in combinations((slot for form in slots for slot in form), 2)
        if a["lo"] == b["lo"]
    )
    lines = [
        MARKER,
        "## Section I counts and distances",
        "",
        "All allocations below are R6 assumptions. Counts include set members.",
        "",
    ]

    def header(label: str) -> None:
        lines.append(f"| {label} | " + " | ".join(FORMS) + " |")
        lines.append("|---" * (1 + len(FORMS)) + "|")

    def row(label, values) -> None:
        lines.append(f"| {label} | " + " | ".join(map(str, values)) + " |")

    for label, field, keys in (
        ("Unit", "unit", K.UNIT_TARGETS),
        ("Topic", "topic", sorted(index.topic_unit)),
        ("Skill", "skill", sorted({s["skill"] for form in slots for s in form})),
        ("Stimulus", "stimulus_type", K.STIMULUS_MIX),
        ("Difficulty", "difficulty", K.DIFFICULTY_SPLIT),
        ("Planned key", "planned_key", K.OPTION_LETTERS),
        ("Option order", "option_order", K.OPTION_ORDERS),
        ("Cluster (batch total)", "cluster", K.CLUSTERS_STANDALONE + K.CLUSTERS_IN_SETS),
    ):
        header(label)
        counts = [Counter(s[field] for s in form) for form in slots]
        for key in keys:
            values = [count[key] for count in counts]
            row(f"{key} ({sum(values)})" if field == "cluster" else key, values)
        lines.append("")

    header("Cognitive demand")
    demands = [
        Counter(re.findall(r"^  - number: \d+  # (\w+)$", path.read_text(encoding="utf-8"), re.M))
        for path in sorted(BLUEPRINT_DIR.glob("exam-*.yaml"))
    ]
    for level in ("recognition", "application", "judgment"):
        row(level, (counts[level] for counts in demands))
    lines.append("")
    header("Form checks")
    row(
        "Skill categories 1 / 2 / 3",
        (" / ".join(map(str, f["skill_split"])) for f in FORMS.values()),
    )
    row("AI output reviews", (sum(s["ai_support"] == "output-review" for s in f) for f in slots))
    row("In sets", (sum(s["set_id"] is not None for s in f) for f in slots))
    row("Distinct LOs", (len({s["lo"] for s in f}) for f in slots))
    row("Distinct EKs", (len({e for s in f for e in s["ek"]}) for f in slots))
    row(
        "Mean difficulty",
        (f"{sum(K.DIFFICULTY_INDEX[s['difficulty']] for s in f) / len(f):.3f}" for f in slots),
    )
    row(
        "Hard by quarter",
        (
            " / ".join(
                str(sum(s["difficulty"] == "hard" for s in f[q : q + K.DIFFICULTY_QUARTER]))
                for q in range(0, K.QUESTIONS, K.DIFFICULTY_QUARTER)
            )
            for f in slots
        ),
    )
    lines.append("")
    header("Key positions differing")
    grids = [[s["planned_key"] for s in form] for form in slots]
    for name, grid in zip(FORMS, grids, strict=True):
        row(name, (grid_distance(grid, other) if grid is not other else "—" for other in grids))

    lines.append("")
    header("Planned keys by question")
    for start in range(0, K.QUESTIONS, 10):
        row(f"{start + 1}–{start + 10}", ("".join(grid[start : start + 10]) for grid in grids))

    lines.append("")
    header("Set · positions and skills")
    for sid in sorted({s["set_id"][-3:] for form in slots for s in form if s["set_id"]}):
        cells = []
        for form in slots:
            members = [s for s in form if (s["set_id"] or "").endswith(sid)]
            skills = ", ".join(s["skill"] for s in members)
            cells.append(f"{members[0]['number']}–{members[-1]['number']} · {skills}")
        row(sid, cells)

    lines.extend(["", "## Section II source kinds by part", ""])
    header("Part")
    for letter in K.FRQ_PARTS:
        cells = []
        for form in FORMS.values():
            frq = form["frq"]
            kinds = {f"S{i}": src["kind"] for i, src in enumerate(frq["sources"], 1)}
            cells.append(
                " + ".join(
                    sorted(
                        {
                            kinds[ref]
                            for part in frq["parts"]
                            if part["part"] == letter
                            for ref in part["source_refs"]
                        }
                    )
                )
            )
        row(letter, cells)

    gaps = [grid_distance(a, b) for a, b in combinations(grids, 2)]
    concepts = {s["fingerprint"]["concept"] for f in slots for s in f}
    lines.extend(
        [
            "",
            f"The planned grids differ in {min(gaps)}–{max(gaps)} positions. "
            f"Of the {distances.total()} same-LO slot pairs, {distances[2]} differ in two "
            f"fingerprint fields and {distances[3]} differ in all three. "
            f"The plans use {len(concepts)} distinct MCQ concept labels.",
        ]
    )
    covered = {ek for f in slots for s in f for ek in s["ek"]}
    lines.extend(
        [
            "",
            "## Section I fingerprints by LO and exam",
            "",
            f"The batch uses {len(covered)} of {len(index.ek_lo)} EKs "
            f"({len(covered) / len(index.ek_lo):.1%}). "
            "Cells give question number, task shape, evidence kind, direction and concept. "
            "The minimum distance Δ counts differences in the first three fingerprint fields "
            "across all pairs for that LO, including pairs on one form. Concept does not count.",
            "",
        ]
    )
    header("LO (min Δ)")
    for lo in sorted(index.lo_topic):
        cells = []
        fingerprints = []
        for form in slots:
            items = []
            for slot in form:
                if slot["lo"] != lo:
                    continue
                fp = slot["fingerprint"]
                fingerprints.append(fp)
                items.append(
                    f"**{slot['number']:02}** {fp['task_shape']} / {fp['evidence_kind']} / "
                    f"{fp['direction']}<br>{fp['concept']}"
                )
            cells.append("<br><br>".join(items) or "—")
        delta = min(
            sum(a[k] != b[k] for k in K.FINGERPRINT_DISTANCE_FIELDS)
            for a, b in combinations(fingerprints, 2)
        )
        row(f"{lo} ({delta})", cells)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    readme = BLUEPRINT_DIR / "README.md"
    prose = readme.read_text(encoding="utf-8").partition(MARKER)[0]
    readme.write_text(prose.rstrip() + "\n\n" + report(), encoding="utf-8")
