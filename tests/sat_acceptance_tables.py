"""Reproducible offline SAT acceptance tables from current checked evidence."""

# Markdown row strings are intentionally wider than Python source lines.
# ruff: noqa: E501

from __future__ import annotations

import argparse
import shutil
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from apcy.sat_solves import SolveModule, import_solves
from apcy.yamlio import load_yaml
from sat_checked_forms import ROOT, checked_drafts
from sat_route_checks import check_routes


def _cell(value: Any) -> str:
    return str(value).replace("\\", r"\textbackslash{}").replace("|", r"\|").replace("\n", " ").replace("\r", " ")


def _current_solves(form: str, module_id: str) -> tuple[str, dict[str, Any], dict[str, dict[str, Any]]]:
    source = SolveModule.load(form, module_id, repo=ROOT, reviews=Path("reviews/sat"))
    source_dir = ROOT / "reviews/sat" / form / "timed" / module_id / source.source_sha256
    lines = ("gpt-astra", "gpt-terra")
    seals = [source_dir / line / "seal.json" for line in lines]
    if not all(path.is_file() and not path.is_symlink() for path in seals):
        raise ValueError(f"{form}/{module_id}: current source must have both verified seals")
    with tempfile.TemporaryDirectory(prefix="sat-acceptance-evidence-") as temporary:
        staged = []
        for seal in seals:
            target = Path(temporary) / seal.parent.name
            shutil.copytree(seal.parent, target)
            staged.append(target / "seal.json")
        result = import_solves(source, staged)
    answers = {line: load_yaml(path.parent / "answers.yaml") for line, path in zip(lines, seals)}
    return source.source_sha256, result, answers


def _passage_words(item: dict[str, Any], base: Path) -> int:
    from apcy.sat_items import passage_blocks

    words = []
    for block in passage_blocks(item, base):
        if block["type"] == "paragraph":
            words.append(block["text"])
        elif block["type"] == "table":
            words.extend(block["columns"])
            words.extend(cell for row in block["rows"] for cell in row)
            words.append(block["alt"])
        elif block["type"] == "figure":
            words.extend((block["alt"], block["long_description"]))
        elif block["type"] in {"math-inline", "math-display"}:
            words.append(block["tex"])
    return sum(len(text.split()) for text in words)


@lru_cache(maxsize=4)
def _context(form: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    if form not in {f"sat-{n}" for n in range(2, 6)}:
        raise ValueError(f"unsupported form: {form}")
    blueprint = load_yaml(ROOT / "blueprints/sat" / f"{form}.yaml")
    ledger = checked_drafts(form)
    if len(ledger.get("rows", [])) != 147:
        raise ValueError(f"{form}: expected 147 checked rows")
    modules = {m["id"]: m for m in blueprint["modules"]}
    slots = {s["id"]: (m, s) for m in modules.values() for s in m["slots"]}
    rows = {r["item"]: r for r in ledger["rows"]}
    if set(slots) != set(rows):
        raise ValueError(f"{form}: checked ledger does not cover blueprint slots")
    for item, row in rows.items():
        if len(row.get("solves", [])) != 2 or any(
            s.get("blind") is not True for s in row["solves"]
        ):
            raise ValueError(f"{form}/{item}: missing verified blind returns")
        if any(s.get("seconds") is None for s in row["solves"]):
            raise ValueError(f"{form}/{item}: missing measured times")
    return blueprint, modules, ledger


def slots_markdown(form: str) -> str:
    blueprint, modules, ledger = _context(form)
    route = check_routes(form, reviews=ROOT / "reviews/sat" / form)
    route_ids = {
        i: [
            p
            for p, x in route["paths"].items()
            if i
            in {
                s["id"]
                for mid in next(q["modules"] for q in blueprint["paths"] if q["id"] == p)
                for s in modules[mid]["slots"]
            }
        ]
        for i in (r["item"] for r in ledger["rows"])
    }
    out = [
        f"# {form.upper()} slot, route and demand index",
        "",
        "P marks an unscored pretest slot. Times are module planned seconds; this is a design budget, not a per-item timer.",
        "",
        "| Item | Skill | Domain | Response | P | Target seconds | Routes |",
        "|---|---|---|---|---|---:|---|",
    ]
    for row in ledger["rows"]:
        module, slot = next(
            (m, s) for m in modules.values() for s in m["slots"] if s["id"] == row["item"]
        )
        out.append(
            f"| {row['item']} | {slot['skill']} | {slot['domain']} | {slot['format']} | {'P' if slot['pretest'] else ''} | {slot['seconds']} | {', '.join(route_ids[row['item']])} |"
        )
    out += [
        "",
        "## Route and demand summary",
        "",
        "| Route | Presented | Scored | Pretest | Minutes | Domain counts (presented) |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for key, value in route["paths"].items():
        domains = ", ".join(f"{k} {v}" for k, v in sorted(value["domains"].items()))
        out.append(
            f"| {key} | {value['presented']} | {value['scored']} | {value['pretest']} | {value['minutes']} | {domains} |"
        )
    out += [
        "",
        "Passage words count whitespace-separated tokens in every student-facing passage block, including paired-text labels, table cells and descriptions, and figure alt text and descriptions. Math expressions count as whitespace-separated tokens from their TeX source.",
        "",
        "| Module | Student text words |",
        "|---|---:|",
    ]
    for mid in modules:
        if mid.startswith("r"):
            count = 0
            for item in ROOT.joinpath("items/sat", form).glob(f"{form}-{mid}-q*.yaml"):
                record = load_yaml(item)
                count += _passage_words(record, ROOT / "items/sat" / form)
            out.append(f"| {mid} | {count} |")
    return "\n".join(out) + "\n"


def blind_results_markdown(form: str) -> str:
    blueprint, modules, ledger = _context(form)
    out = [
        f"# {form.upper()} sealed student results",
        "",
        "Each row reports the two verified blind lines, exact elapsed seconds and time provenance from the current signed answer files, plus the current three-rater panel median. Seals verify source and answer provenance. Solve timings include model inference and tool latency and do not estimate student completion time. Panel medians are ordinal ratings, not calibrated difficulty.",
        "",
    ]
    panel = check_routes(form, reviews=ROOT / "reviews/sat" / form)["bands"]
    for mid, module in modules.items():
        source, current, answer_files = _current_solves(form, mid)
        out += [
            f"## {mid}",
            "",
            f"Source SHA-256: `{source}`. Return and packet hashes are recorded in each sealed directory under `reviews/sat/{form}/timed/{mid}/{source}/gpt-*/seal.json`.",
            "",
            "| Item | P | Planned s | gpt-astra s | gpt-terra s | Astra | Terra | Panel median | Provenance / flags |",
            "|---|---|---:|---:|---:|---|---|---:|---|",
        ]
        measured = {r["item"]: {s["solver"]["line"]: s for s in r["solves"]} for r in current["rows"]}
        answer_entries_by_number = {
            line: {answer["number"]: answer for answer in doc["answers"]}
            for line, doc in answer_files.items()
        }
        for slot in module["slots"]:
            solves = measured[slot["id"]]
            answer_entries = {
                line: entries[slot["number"]]
                for line, entries in answer_entries_by_number.items()
            }
            flags = []
            for solve in solves.values():
                if not solve.get("agrees", True):
                    flags.append("answer disagreement")
                if solve["seconds"] > 1.5 * slot["seconds"]:
                    flags.append("150% time outlier")
            notes = []
            for line, label in (("gpt-astra", "Astra"), ("gpt-terra", "Terra")):
                issues = answer_entries[line].get("issues", [])
                if issues:
                    notes.append(f"{label}: " + ", ".join(i["kind"] for i in issues))
            provenance = ", ".join(f"{line} {solves[line]['sealed_sha256'][:12]}" for line in solves)
            flags_text = ", ".join(flags + notes) if flags or notes else "none"
            out.append(f"| {_cell(slot['id'])} | {'P' if slot['pretest'] else ''} | {slot['seconds']} | {solves['gpt-astra']['seconds']} ({answer_entries['gpt-astra']['time_kind']}) | {solves['gpt-terra']['seconds']} ({answer_entries['gpt-terra']['time_kind']}) | {_cell(solves['gpt-astra']['answer'])} | {_cell(solves['gpt-terra']['answer'])} | {panel[slot['id']]['median']} | {_cell(provenance + ', ' + flags_text)} |")
    out += [
        "",
        "Observed time is the elapsed time recorded in the signed answer file. Planned time is the blueprint budget. A 150% outlier means elapsed time exceeds 1.5 times that budget. Solve timings include inference and tool latency and do not estimate student completion time. Panel medians are ordinal ratings and do not estimate calibrated difficulty.",
    ]
    return "\n".join(out) + "\n"


def pilot_markdown(form: str) -> str:
    blueprint, modules, _ = _context(form)
    route = check_routes(form, reviews=ROOT / "reviews/sat" / form)
    out = [
        f"# {form.upper()} route and timing summary",
        "",
        "Observed module timing summarizes signed model solve elapsed times, including inference and tool latency. Planned timing is the blueprint budget. These solve times do not estimate student completion time. Panel ratings are ordinal and do not estimate calibrated difficulty.",
        "",
        "| Module | Budget minutes | Planned seconds | Median Astra seconds | Median Terra seconds | 150% outliers | Panel presented mean | Panel scored mean |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mid, module in modules.items():
        rows = [r for r in _context(form)[2]["rows"] if r["item"].startswith(f"{form}-{mid}-")]
        by_line = {
            line: sorted(
                s["seconds"] for r in rows for s in r["solves"] if s["solver"]["line"] == line
            )
            for line in ("gpt-astra", "gpt-terra")
        }

        def med(vals: list[int]) -> float:
            middle = len(vals) // 2
            if len(vals) % 2:
                return float(vals[middle])
            return (vals[middle - 1] + vals[middle]) / 2

        outliers = sum(
            s["seconds"] > 1.5 * slot["seconds"]
            for r in rows
            for s in r["solves"]
            for slot in module["slots"]
            if slot["id"] == r["item"]
        )
        summary = route["modules"][mid]
        out.append(
            f"| {mid} | {module['minutes']} | {sum(s['seconds'] for s in module['slots'])} | {med(by_line['gpt-astra'])} | {med(by_line['gpt-terra'])} | {outliers} | {float(summary['presented']['mean']):.3f} | {float(summary['scored']['mean']):.3f} |"
        )
    out += [
        "",
        "Route totals, domain counts and panel vote medians come from the route checker. Panel means include pretests in presented means and exclude them in scored means. Model solve times include inference and tool latency and do not estimate student completion time. Panel ratings are ordinal and do not estimate calibrated difficulty.",
    ]
    return "\n".join(out) + "\n"


def write_tables(form: str, output: Path) -> None:
    if output.exists():
        raise FileExistsError(f"output path already exists: {output}")
    output.mkdir(parents=True)
    (output / "slots.md").write_text(slots_markdown(form), encoding="utf-8")
    (output / "blind-results.md").write_text(blind_results_markdown(form), encoding="utf-8")
    (output / "pilot.md").write_text(pilot_markdown(form), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("form", choices=[f"sat-{n}" for n in range(2, 6)])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    write_tables(args.form, args.output)
