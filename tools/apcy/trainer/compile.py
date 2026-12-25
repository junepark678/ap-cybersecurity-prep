"""`apcy trainer compile -o DIR`: the packs the app loads (ADR 0010 section 3.5).

    DIR/index.js                      APCY_DATA["trainer/index"]
    DIR/packs/<group>.js              APCY_DATA["trainer/pack/<group>"]
    DIR/figures/<skill>/<name>.svg

Nothing is written unless the whole bank passes `apcy trainer check`. The same content gives the
same bytes. Withdrawn revisions are left out.

`--program NAME`, which repeats, checks and packs those programs alone.

`--source DIR` compiles another tree laid out like trainer/, such as the app's synthetic fixture.
It has no locks or solves and uses `x-` ids, so only the schemas are applied to it.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from apcy import blocks
from apcy.schemas import format_path
from apcy.trainer.check import EXAMPLES, block_lists, check, schema_problems
from apcy.trainer.load import SKILLS, Bank, Report, Skill, load
from apcy.yamlio import load_json

VARIANT = re.compile(r"(.+-t[0-9]{1,2}[emh])-([0-9]{3})")


def script(name: str, value: Any) -> bytes:
    """One data file, registered under the app's CSP-safe `APCY_DATA` mechanism."""
    data = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return (
        f"(function(r){{r[{json.dumps(name)}]={data};}})(self.APCY_DATA=self.APCY_DATA||{{}});\n"
    ).encode()


def _move_figures(skill: Skill, lists: Any, files: dict[str, bytes]) -> None:
    for field, value in lists:
        for _, block in blocks.iter_blocks(value, field):
            if block.get("type") == "figure":
                name = block["src"].removeprefix("figures/")
                files[f"figures/{skill.id}/{name}"] = (skill.directory / block["src"]).read_bytes()
                block["src"] = f"figures/{skill.id}/{name}"


def _sheet_lists(sheet: dict[str, Any]) -> list[tuple[str, Any]]:
    lists = [("key_idea", sheet["key_idea"])]
    for example in (example for part in EXAMPLES for example in sheet.get(part, [])):
        lists += [("prompt", example["prompt"]), ("answer", example["answer"])]
        lists += [("do", step["do"]) for step in example["steps"]]
    return lists


def pool(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Index entries. The variants of one template level share an entry with a count `n` when their
    numbers run from 001 without a hole."""
    families: dict[str, list[tuple[int, dict[str, Any]]]] = {}
    for item in items:
        entry = {
            "id": item["id"],
            "rev": item["rev"],
            "d": item["difficulty"][0],
            "s": item["est_seconds"],
        }
        match = VARIANT.fullmatch(item["id"])
        key, number = (match[1], int(match[2])) if match else (item["id"], 0)
        families.setdefault(key, []).append((number, entry))
    entries = []
    for key, rows in families.items():
        same = len({(entry["rev"], entry["d"], entry["s"]) for _, entry in rows}) == 1
        if same and [number for number, _ in rows] == list(range(1, len(rows) + 1)):
            entries.append({**rows[0][1], "id": key, "n": len(rows)})
        else:
            entries += [entry for _, entry in rows]
    return entries


def build(bank: Bank) -> dict[str, bytes]:
    """Every output file by its path under the output directory. The bank must have passed."""
    files: dict[str, bytes] = {}
    groups: dict[str, list[Skill]] = {}
    for skill in bank.skills.values():
        groups.setdefault(skill.row["group"], []).append(skill)
    packs, pools, sheets = [], {}, []
    for group, skills in groups.items():
        items, group_sheets, holding = [], [], []
        for skill in skills:
            mine = []
            for item in skill.items:
                if bank.withdrawal(item.id, item.data["rev"]):
                    continue
                data = {"skill": skill.id, **copy.deepcopy(item.data)}
                _move_figures(skill, block_lists(data), files)
                mine.append(data)
            if not mine:
                continue
            items += mine
            holding.append(skill.id)
            pools[skill.id] = pool(mine)
            if skill.sheet is not None:
                sheet = copy.deepcopy(skill.sheet)
                _move_figures(skill, _sheet_lists(sheet), files)
                group_sheets.append(sheet)
                sheets.append({name: sheet[name] for name in ("skill", "rev", "title", "minutes")})
        if not items:
            continue
        data = script(
            f"trainer/pack/{group}",
            {"format": 1, "id": group, "items": items, "sheets": group_sheets},
        )
        files[f"packs/{group}.js"] = data
        packs.append(
            {
                "id": group,
                "program": skills[0].program,
                "file": f"packs/{group}.js",
                "hash": hashlib.sha256(data).hexdigest(),
                "skills": holding,
            }
        )
    hashes = "".join(pack["hash"] for pack in packs)
    index = {
        "format": 1,
        "content_version": hashlib.sha256(hashes.encode()).hexdigest()[:16],
        "skills": [skill.row for skill in bank.skills.values()],
        "packs": packs,
        "pools": pools,
        "sheets": sheets,
        "voids": [{"id": r["id"], "revs": r["revs"]} for r in bank.withdrawn if r["void"]],
    }
    files["index.js"] = script("trainer/index", index)
    return files


def payload(data: bytes) -> Any:
    """The value a compiled data file registers."""
    text = data.decode()
    start = text.index("]=") + 2
    return json.loads(text[start : text.rindex(";})(")])


def _sample(pack: dict[str, Any]) -> dict[str, Any]:
    """The pack with one variant of each template level. The variants of a level come from one
    generator, and validating thousands of them would not fit the gate's time."""
    items = [
        item
        for item in pack["items"]
        if not (match := VARIANT.fullmatch(item["id"])) or match[2] == "001"
    ]
    return {**pack, "items": items or pack["items"]}


def _source_problems(bank: Bank, report: Report) -> None:
    for skill in bank.skills.values():
        for schema, name, document in (
            ("trainer-item", "items.yaml", skill.document),
            ("trainer-sheet", "sheet.yaml", skill.sheet),
        ):
            if document is not None:
                report.problems += [
                    f"{skill.path}/{name}: {format_path(where)}: {message}"
                    for where, message in schema_problems(schema, document)
                ]


def compile_packs(
    root: Path, output: Path, source: Path | None = None, programs: Sequence[str] = ()
) -> Report:
    """`programs` limits the check and the output to those programs' skills; empty means all."""
    if source is None:
        rows = load_json(root / SKILLS)["skills"] if programs else []
        bank, report = check(root, [row["id"] for row in rows if row["program"] in programs])
    else:
        bank, report = load(root, source)
    if programs:
        bank.skills = {k: v for k, v in bank.skills.items() if v.program in programs}
    if source is not None:
        _source_problems(bank, report)
        if not any(skill.items for skill in bank.skills.values()):
            report.add(source.as_posix(), "no content/<program>/<skill>/items.yaml to compile")
    if report.problems:
        return report
    try:
        files = build(bank)
    except OSError as error:
        report.add(str(error.filename), "cannot read this figure")
        return report
    for name, data in files.items():
        if name.endswith(".js"):
            value = payload(data)
            schema = "trainer-index" if name == "index.js" else "trainer-pack"
            report.problems += [
                f"{name}: {format_path(where)}: {message}"
                for where, message in schema_problems(
                    schema, value if name == "index.js" else _sample(value)
                )
            ]
    if report.problems:
        return report
    for path in [*output.glob("packs/*.js"), *output.glob("figures/*/*.svg")]:
        path.unlink()
    for name, data in files.items():
        (output / name).parent.mkdir(parents=True, exist_ok=True)
        (output / name).write_bytes(data)
    return report
