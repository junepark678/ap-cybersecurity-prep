"""Build a deterministic study crosswalk for all frozen SAT bank paths."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from apcy.study import _slug

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "profiles/sat/1.json"
BLUEPRINTS = ROOT / "reviews/sat"
GUIDE_DIR = ROOT / "study-sat/guides"
PRACTICE_DIR = ROOT / "study-sat/practice"
DRILL_DIR = ROOT / "study-sat/sets"
OUTPUT = ROOT / "reviews/sat/batch/study-map.md"
DRILLS = ("mixed", "mixed-two", "graphing", "regression", "reference")
SKILL_RE = re.compile(r"\b(?:RW|M)-(?:[A-Z]+-)?\d{2}\b")


def read_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def drill_skills() -> dict[str, set[str]]:
    result = {}
    for name in DRILLS:
        source = (ROOT / f"study-sat/answers/{name}.md").read_text(encoding="utf-8")
        result[name] = set(SKILL_RE.findall(source))
    return result


def guide_anchor(slug: str, skill: str) -> str:
    source = GUIDE_DIR / f"{slug}.md"
    prefix = f"## {skill} "
    for line in source.read_text(encoding="utf-8").splitlines():
        if line.startswith(prefix):
            return _slug(line.removeprefix("## "))
    raise ValueError(f"{source}: missing section for {skill}")


def build_map() -> str:
    domains = json.loads(PROFILE.read_text(encoding="utf-8"))["domains"]
    skills = {s["id"]: s["label"] for d in domains for s in d["skills"]}
    drills = drill_skills()
    referenced: set[str] = set()
    lines = [
        "# SAT bank study crosswalk",
        "",
        "Frozen slot skills link to the student guide and matching worksheet. Listed drills are",
        "supplemental student sheets whose skill IDs appear in their separate keys. Keys are used",
        "only to map coverage and are never linked here.",
        "",
        "The frozen manifests define five forms and four paths per form, 20 paths total. Each path",
        "has 98 slots across four modules, including eight pretest slots. Pretest rows",
        "remain listed because they occupy blueprint positions. No editorial approval is inferred.",
        "",
        f"Coverage inventory: {len(skills)} blueprint skills and "
        f"{sum(len(d['skills']) for d in domains)} skill records across {len(DRILLS)} drills.",
        "All eight guide and worksheet pairs and all five drills are included.",
        "",
    ]
    for form_num in range(1, 6):
        form = f"sat-{form_num}"
        manifest = read_yaml(BLUEPRINTS / form / "blueprint.yaml")["rounds"][0]
        slot_by_id = {slot["id"]: slot for slot in manifest["slots"]}
        blueprint = read_yaml(ROOT / f"blueprints/sat/{form}.yaml")
        modules = {module["id"]: module for module in blueprint["modules"]}
        paths = blueprint["paths"]
        lines.extend([f"## {form}", ""])
        for path in paths:
            lines.extend([f"### Path {path['id']}", ""])
            path_slots = []
            for module_id in path["modules"]:
                module = modules[module_id]
                ids = [s["id"] for s in module["slots"]]
                path_slots.extend(slot_by_id[i] for i in ids)
                module_skills = sorted({slot_by_id[i]["skill"] for i in ids})
                pretests = sum(bool(slot_by_id[i]["pretest"]) for i in ids)
                lines.append(f"**{module_id}** — {len(ids)} slots, {pretests} pretest.")
                lines.append("")
                for skill in module_skills:
                    if skill not in skills:
                        raise ValueError(f"Unknown frozen skill {skill}")
                    prefix, domain = skill.split("-")[:2]
                    slug = f"{'rw' if prefix == 'RW' else 'm'}-{domain.lower()}"
                    label = skills[skill]
                    anchor = guide_anchor(slug, skill)
                    guide = f"[guide](../../../study-sat/guides/{slug}.md#{anchor})"
                    practice = f"[worksheet](../../../study-sat/practice/{slug}.md)"
                    extra = [
                        f"[{name}](../../../study-sat/sets/{name}.md)"
                        for name in DRILLS
                        if skill in drills[name]
                    ]
                    referenced.add(f"guides/{slug}.md")
                    referenced.add(f"practice/{slug}.md")
                    referenced.update(f"sets/{name}.md" for name in DRILLS if skill in drills[name])
                    link_text = " · ".join([guide, practice, *extra])
                    lines.append(f"- {skill} {label} — {link_text}")
                lines.append("")
            if len(path_slots) != 98:
                raise ValueError(
                    f"{form} path {path['id']}: expected 98 slots, found {len(path_slots)}"
                )
            if sum(bool(slot["pretest"]) for slot in path_slots) != 8:
                raise ValueError(f"{form} path {path['id']}: expected eight pretest slots")
    expected = {
        f"{role}/{file.name}"
        for role, folder in (("guides", GUIDE_DIR), ("practice", PRACTICE_DIR))
        for file in folder.glob("*.md")
    }
    expected |= {f"sets/{name}.md" for name in DRILLS}
    missing = sorted(expected - referenced)
    if missing:
        raise ValueError("Unmapped study sources: " + ", ".join(missing))
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    OUTPUT.write_text(build_map(), encoding="utf-8")


if __name__ == "__main__":
    main()
