"""Write the generated tables of blueprints/sat/README.md.

``uv run python tests/sat_blueprint_tables.py --write`` replaces the text between the table markers
of the README with the tables computed from the generator; ``--check`` (the default) exits 1 when
the README is out of date. A test runs the check.
"""

from __future__ import annotations

import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K

README = Path("blueprints/sat/README.md")
START, END = "<!-- tables:start -->", "<!-- tables:end -->"


def _mean(slots: list[dict[str, Any]]) -> Fraction:
    return Fraction(sum(K.BAND_INDEX[s["difficulty"]] for s in slots), len(slots))


def _row(*cells: object) -> str:
    return "| " + " | ".join(str(cell) for cell in cells) + " |"


def _positions(module: dict[str, Any], field: str, value: Any) -> str:
    found = [i for i, slot in enumerate(module["slots"], 1) if slot[field] == value]
    return ", ".join(f"{i:02d}" for i in found)


def tables() -> str:
    forms = B.generate_all()
    out: list[str] = []
    out += ["### Modules", ""]
    out += [
        _row(
            "Module",
            "Section",
            "Slots",
            "Pretest",
            "Scored",
            "Minutes",
            "Easy/medium/hard",
            "Mean index",
            "Planned seconds, all forms",
        ),
        _row(*["---"] * 9),
    ]
    for module_id in K.MODULE_IDS:
        copies = [next(m for m in f["modules"] if m["id"] == module_id) for f in forms.values()]
        first = copies[0]
        seconds = [sum(s["seconds"] for s in m["slots"]) for m in copies]
        out.append(
            _row(
                f"`{module_id}`",
                first["section"],
                len(first["slots"]),
                K.PRETEST_PER_MODULE,
                len(first["slots"]) - K.PRETEST_PER_MODULE,
                first["minutes"],
                "/".join(str(n) for n in first["mix"]),
                f"{float(_mean(first['slots'])):.3f}",
                f"{min(seconds):,} to {max(seconds):,} of {first['minutes'] * 60:,}",
            )
        )
    out += ["", "### The four paths (identical on all five forms)", ""]
    out += [
        _row(
            "Path",
            "Modules",
            "Presented",
            "Pretest",
            "Scored",
            "Minutes",
            "Math SPR (presented/scored)",
        ),
        _row(*["---"] * 7),
    ]
    record = forms["sat-1"]
    by_id = {m["id"]: m for m in record["modules"]}
    for path in record["paths"]:
        slots = [s for name in path["modules"] for s in by_id[name]["slots"]]
        spr = [s for s in slots if s["format"] == "spr"]
        out.append(
            _row(
                path["id"],
                " + ".join(f"`{m}`" for m in path["modules"]),
                len(slots),
                sum(1 for s in slots if s["pretest"]),
                sum(1 for s in slots if not s["pretest"]),
                sum(by_id[m]["minutes"] for m in path["modules"]),
                f"{len(spr)}/{sum(1 for s in spr if not s['pretest'])}",
            )
        )
    out += ["", "### Domains on every path", ""]
    out += [_row("Domain", "Published share", "Presented", "Pretest", "Scored"), _row(*["---"] * 5)]
    slots = [s for name in record["paths"][0]["modules"] for s in by_id[name]["slots"]]
    presented = Counter(s["domain"] for s in slots)
    pretest = Counter(s["domain"] for s in slots if s["pretest"])
    for domain in (*K.RW_DOMAINS, *K.MATH_DOMAINS):
        out.append(
            _row(
                domain,
                f"{K.DOMAIN_SHARES[domain]}%",
                presented[domain],
                pretest[domain],
                presented[domain] - pretest[domain],
            )
        )
    out += ["", "### Placement by form", ""]
    out += [
        _row("Form", "Module", "Pretest slots", "SPR slots", "Graphic slots"),
        _row(*["---"] * 5),
    ]
    for name, form in forms.items():
        for module in form["modules"]:
            if module["id"] in ("r2-upper", "m2-upper"):
                continue
            label = {"r2-lower": "`r2-*`", "m2-lower": "`m2-*`"}.get(
                module["id"], f"`{module['id']}`"
            )
            graphics = ", ".join(
                f"{i:02d} {s['stimulus']['graphic']}"
                for i, s in enumerate(module["slots"], 1)
                if s["stimulus"]["graphic"] != "none"
            )
            spr = _positions(module, "format", "spr") or "none"
            out.append(_row(name, label, _positions(module, "pretest", True), spr, graphics))
    out += ["", "### Reference digests of the slots", ""]
    out += [_row("Form", "SHA-256 of the slot lists"), _row("---", "---")]
    for name, form in forms.items():
        out.append(_row(name, f"`{B.slot_digest(form)}`"))
    return "\n".join(out) + "\n"


def render(text: str) -> str:
    head, rest = text.split(START, 1)
    _old, tail = rest.split(END, 1)
    return f"{head}{START}\n\n{tables()}\n{END}{tail}"


def main(argv: list[str]) -> int:
    text = README.read_text(encoding="utf-8")
    new = render(text)
    if "--write" in argv:
        README.write_text(new, encoding="utf-8")
        return 0
    if new != text:
        print(
            f"{README}: tables out of date; run tests/sat_blueprint_tables.py --write",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
