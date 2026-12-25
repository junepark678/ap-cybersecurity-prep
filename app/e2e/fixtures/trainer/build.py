"""Compile the authored fxtrainer fixture into `compiled/`, laid out like dist/trainer.

This is the smallest compiler the fixture needs and it checks nothing.
`apcy trainer compile` (#524) replaces it.
Run it with `uv run python app/e2e/fixtures/trainer/build.py`.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any

from apcy.yamlio import load_json, load_yaml

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parents[3] / "trainer/skills.json"
VARIANT = re.compile(r"(.+-t[0-9]{1,2}[emh])-[0-9]{3}")


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def script(key: str, value: Any) -> str:
    body = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return f'(function(r){{r["{key}"]={body};}})(self.APCY_DATA=self.APCY_DATA||{{}});\n'


def placed(node: Any, skill: str) -> Any:
    """A skill directory's figures/<name>.svg is figures/<skill>/<name>.svg once compiled."""
    if isinstance(node, list):
        return [placed(child, skill) for child in node]
    if not isinstance(node, dict):
        return node
    out = {key: placed(child, skill) for key, child in node.items()}
    if out.get("type") == "figure":
        out["src"] = out["src"].replace("figures/", f"figures/{skill}/", 1)
    return out


def build(out: Path) -> None:
    skills = load_json(SKILLS)["skills"]
    packs: dict[str, dict[str, Any]] = {}
    members: dict[str, list[dict[str, Any]]] = {}
    pools: dict[str, list[dict[str, Any]]] = {}
    sheets = []
    for skill in skills:
        source = HERE / "content" / skill["program"] / skill["id"]
        if not source.is_dir():
            continue
        group = skill["group"]
        pack = packs.setdefault(group, {"format": 1, "id": group, "items": [], "sheets": []})
        members.setdefault(group, []).append(skill)
        entries: dict[str, dict[str, Any]] = {}
        for item in load_yaml(source / "items.yaml")["items"]:
            pack["items"].append({"skill": skill["id"], **placed(item, skill["id"])})
            variant = VARIANT.fullmatch(item["id"])
            key = variant[1] if variant else item["id"]
            entry = entries.setdefault(
                key,
                {
                    "id": key,
                    "rev": item["rev"],
                    "d": item["difficulty"][0],
                    "s": item["est_seconds"],
                },
            )
            if variant:
                entry["n"] = entry.get("n", 0) + 1
        pools[skill["id"]] = list(entries.values())
        sheet = placed(load_yaml(source / "sheet.yaml"), skill["id"])
        pack["sheets"].append(sheet)
        sheets.append({key: sheet[key] for key in ("skill", "rev", "title", "minutes")})
        for figure in sorted(source.glob("figures/*.svg")):
            (out / "figures" / skill["id"]).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(figure, out / "figures" / skill["id"] / figure.name)

    (out / "packs").mkdir(parents=True, exist_ok=True)
    listed = []
    for group, pack in packs.items():
        text = script(f"trainer/pack/{group}", pack)
        (out / "packs" / f"{group}.js").write_text(text, encoding="utf-8")
        listed.append(
            {
                "id": group,
                "program": members[group][0]["program"],
                "file": f"packs/{group}.js",
                "hash": digest(text),
                "skills": [skill["id"] for skill in members[group]],
            }
        )
    index = {
        "format": 1,
        "content_version": digest("".join(pack["hash"] for pack in listed))[:16],
        "skills": skills,
        "packs": listed,
        "pools": pools,
        "sheets": sheets,
        "voids": [
            {"id": row["id"], "revs": row["revs"]}
            for row in load_yaml(HERE / "withdrawn.yaml")["withdrawn"]
            if row["void"]
        ],
    }
    (out / "index.js").write_text(script("trainer/index", index), encoding="utf-8")


if __name__ == "__main__":
    shutil.rmtree(HERE / "compiled", ignore_errors=True)
    build(HERE / "compiled")
