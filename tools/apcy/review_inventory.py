"""Offline comparison inventory for reviewers after the blind solve."""

from collections import Counter, defaultdict
from pathlib import Path

from apcy.blueprint_constants import EXAMS, OPTION_LETTERS, QUESTIONS
from apcy.drafted import DraftedExam, load_drafted
from apcy.package import item_hash, sha256_hex


def inventory(forms: list[DraftedExam]) -> str:
    groups = defaultdict(list)
    keys = defaultdict(Counter)
    lines = [
        "# Section I comparison inventory",
        "",
        "Use after the blind solve. Key counts are descriptive. Read every shared source "
        "with each member and compare each question with earlier and later questions.",
        "",
        "Record the shortest sufficient reasoning, the alternative it rules out and "
        "whether another question supplies either. Check across topics as well as within them.",
        "",
    ]
    seen = set()
    for form in sorted(forms, key=lambda f: f.name):
        if form.problems:
            raise ValueError("\n".join(form.problems))
        if not form.items or form.name in seen:
            raise ValueError(f"{form.name}: empty or repeated exam")
        seen.add(form.name)
        lines.extend([f"## {form.name}", ""])
        hashes = []
        for number, item in sorted(form.items.items()):
            name = item["id"]
            ref = item.get("set_id")
            actual = (item.get("stimulus") or {}).get("ref")
            if ref != actual or (ref and ref not in form.stimuli):
                raise ValueError(f"{name}: inconsistent shared stimulus")
            key = item["key"]
            if key not in tuple(OPTION_LETTERS):
                raise ValueError(f"{name}: invalid key")
            hashes.append(item_hash(item, form.stimuli))
            topic, lo = item["topic"], item["lo"]
            kind = "Shared" if ref else "Standalone"
            for scope in (form.name, "Bank"):
                for group in (kind, f"Topic {topic}"):
                    keys[scope, group][key] += 1
            groups["Learning objective", lo].append(name)
            groups["Topic", topic].append(name)
            if item.get("ai_support") == "output-review":
                groups["AI output", "review"].append(name)
            if ref:
                groups["Shared source", ref].append(name)
            concept = item["fingerprint"]["concept"]
            lines.append(f"- {number}. `{name}` · {lo} · {ref or kind} · {concept}")
        lines.extend(["", f"Ordered item hash digest `{sha256_hex(hashes)}`", ""])

    lines.extend(["## Comparison groups", ""])
    for (kind, label), members in sorted(groups.items()):
        lines.append(f"- {kind} {label} — " + ", ".join(members))
    lines.extend(
        [
            "",
            "## Key counts",
            "",
            "| Scope | Group | A | B | C | D | Total |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for (scope, group), counts in sorted(keys.items()):
        values = " | ".join(str(counts[k]) for k in OPTION_LETTERS)
        lines.append(f"| {scope} | {group} | {values} | {counts.total()} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    forms = [load_drafted(Path("exams") / f"exam-{n}") for n in range(1, EXAMS + 1)]
    for form in forms:
        if form.items.keys() != set(range(1, QUESTIONS + 1)):
            raise SystemExit(f"{form.name}: expected questions 1 through {QUESTIONS}")
    report = inventory(forms)
    target = Path("build/review-inventory.md")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(report, encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
