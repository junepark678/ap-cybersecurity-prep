"""Reproducible offline SAT acceptance tables from current checked evidence."""

# Markdown row strings are intentionally wider than Python source lines.
# ruff: noqa: E501

from __future__ import annotations

import argparse
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from apcy.yamlio import load_yaml
from sat_checked_forms import ROOT, checked_drafts
from sat_route_checks import check_routes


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
        "Second-module text-length balance uses actual student passage text, including R8; ambiguous segmentation remains a flag pending review.",
        "",
        "| Module | Student text words |",
        "|---|---:|",
    ]
    for mid in modules:
        if mid.startswith("r"):
            count = 0
            for item in ROOT.joinpath("items/sat", form).glob(f"{form}-{mid}-q*.yaml"):
                record = load_yaml(item)
                passage = record.get("passage", {})
                paragraphs = passage.get("paragraphs", []) if isinstance(passage, dict) else []
                count += sum(len(str(paragraph).split()) for paragraph in paragraphs)
            out.append(f"| {mid} | {count} |")
    return "\n".join(out) + "\n"


def blind_results_markdown(form: str) -> str:
    blueprint, modules, ledger = _context(form)
    evidence_dir = ROOT / "reviews/sat" / form / "timed"
    out = [
        f"# {form.upper()} sealed student results",
        "",
        "Each row reports the two verified blind lines, exact measured elapsed seconds, and the current three-rater panel median including pretests. Seals establish provenance and information boundaries; they do not establish human approval. Times include solver and tool latency.",
        "",
    ]
    for mid, module in modules.items():
        source = None
        for path in evidence_dir.glob(f"{mid}/*/gpt-astra/seal.json"):
            seal = json.loads(path.read_text())
            if seal.get("source_sha256") == path.parent.parent.name:
                source = seal["source_sha256"]
                break
        if not source:
            raise ValueError(f"{form}/{mid}: current sealed source missing")
        out += [
            f"## {mid}",
            "",
            f"Source SHA-256: `{source}`. Return and packet hashes are recorded in each sealed directory under `reviews/sat/{form}/timed/{mid}/{source}/gpt-*/seal.json`.",
            "",
            "| Item | P | Planned s | gpt-astra s | gpt-terra s | Astra | Terra | Panel median | Provenance / flags |",
            "|---|---|---:|---:|---:|---|---|---:|---|",
        ]
        panel = check_routes(form, reviews=ROOT / "reviews/sat" / form)["bands"]
        for slot in module["slots"]:
            row = next(r for r in ledger["rows"] if r["item"] == slot["id"])
            solves = {s["solver"]["line"]: s for s in row["solves"]}
            kinds = row.get("time_kinds", {})
            flags = []
            for solve in solves.values():
                if not solve.get("agrees", True):
                    flags.append("answer disagreement")
                if solve["seconds"] > 1.5 * slot["seconds"]:
                    flags.append("150% time outlier")
            out.append(
                f"| {slot['id']} | {'P' if slot['pretest'] else ''} | {slot['seconds']} | {solves['gpt-astra']['seconds']} ({kinds.get('gpt-astra', 'unknown')}) | {solves['gpt-terra']['seconds']} ({kinds.get('gpt-terra', 'unknown')}) | {solves['gpt-astra'].get('answer', '—')} | {solves['gpt-terra'].get('answer', '—')} | {panel[slot['id']]['median']} | `{solves['gpt-astra']['sealed_sha256'][:12]}`, `{solves['gpt-terra']['sealed_sha256'][:12]}`; {'; '.join(flags) if flags else 'no solve flag'} |"
            )
    out += [
        "",
        "Observed time is the exact sealed elapsed time; planned time is the blueprint budget. A 150% outlier is observed > 1.5 × planned. No equivalence between model solve time and student time is implied. Panel medians are ordinal editorial ratings, not calibrated difficulty.",
    ]
    return "\n".join(out) + "\n"


def pilot_markdown(form: str) -> str:
    blueprint, modules, _ = _context(form)
    route = check_routes(form, reviews=ROOT / "reviews/sat" / form)
    out = [
        f"# {form.upper()} route and timing summary",
        "",
        "Observed module timing is summarized from measured sealed returns; planned timing is the blueprint budget. This does not attest to student completion time.",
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
        "Route totals, domain counts, and panel vote medians are generated by the route checker. Panel means include pretests in presented means; scored means exclude them. Limitations: model timings include inference and tool latency; ordinal panel ratings are not student calibration; ambiguous evidence is a flag pending human review.",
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
