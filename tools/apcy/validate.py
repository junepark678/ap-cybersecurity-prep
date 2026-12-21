"""`apcy validate`: schema validation plus referential checks for exam records and packages."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from apcy import blocks as blk
from apcy import drill_bank
from apcy import package as pkg
from apcy.schemas import schema_errors
from apcy.versioned import package_from_plan
from apcy.yamlio import LoadError, load_any, load_json, load_yaml

Problem = tuple[str, str]
SAMPLES_VERDICTS = "verdicts.json"
SAMPLE_SCHEMAS = ("exam-package", "exam-package-questions", "exam")


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    checked: list[str] = field(default_factory=list)

    def add(self, file: Path | str, field_path: str, message: str) -> None:
        self.errors.append(f"{file}: {field_path}: {message}")

    def add_all(self, file: Path | str, problems: list[Problem]) -> None:
        for field_path, message in problems:
            self.add(file, field_path, message)

    def load_error(self, error: LoadError) -> None:
        where = f"{error.path}:{error.line}" if error.line else error.path
        self.errors.append(f"{where}: (file): {error.message}")


# ---------------------------------------------------------------------------
# Shared referential helpers
# ---------------------------------------------------------------------------


def parent_code(code: str) -> str:
    """The id of the parent: drop the last dot-separated part (1.2.A.3 -> 1.2.A)."""
    return code.rsplit(".", 1)[0]


def alignment_problems(
    unit: str,
    topic: str,
    lo: str,
    eks: list[str],
    category: int,
    skill: str,
    prefix: str = "",
) -> list[Problem]:
    """unit contains topic, topic contains lo, lo contains every ek, category contains skill."""
    problems: list[Problem] = []
    if parent_code(topic) != unit:
        problems.append((f"{prefix}topic", f"topic {topic} is not in unit {unit}"))
    if parent_code(lo) != topic:
        problems.append((f"{prefix}lo", f"lo {lo} does not belong to topic {topic}"))
    for index, ek in enumerate(eks):
        if parent_code(ek) != lo:
            problems.append((f"{prefix}ek[{index}]", f"ek {ek} does not belong to lo {lo}"))
    if parent_code(skill) != str(category):
        problems.append((f"{prefix}skill", f"skill {skill} is not in skill_category {category}"))
    return problems


def part_label(part: dict[str, Any]) -> str:
    return f"{part.get('part')}{'.' + part['sub'] if part.get('sub') else ''}"


def frq_problems(
    frq: dict[str, Any], parts: list[dict[str, Any]], base_dir: Path | None, prefix: str = ""
) -> list[Problem]:
    """Source ids, row citations, point totals and assessed unions for an FRQ (record or package).

    `parts` is the list that carries evidence_rows, lo, skill and earn_rules; `frq` carries
    sources and the assessed lists.
    """
    problems: list[Problem] = []
    sources = {}
    for index, source in enumerate(frq.get("sources", [])):
        sid = source.get("id")
        if sid in sources:
            problems.append((f"{prefix}sources[{index}].id", f"duplicate source id {sid}"))
        sources[sid] = source
        where = f"{prefix}sources[{index}].blocks"
        problems += blk.check_blocks(source.get("blocks"), where, base_dir)
        problems += blk.check_unique_rows(source.get("blocks"), where)
    seen_parts: set[tuple[Any, Any]] = set()
    total_lo: set[str] = set()
    total_skills: set[str] = set()
    for index, part in enumerate(parts):
        here = f"{prefix}parts[{index}]"
        key = (part.get("part"), part.get("sub"))
        if key in seen_parts:
            problems.append((here, f"duplicate part {part_label(part)}"))
        seen_parts.add(key)
        total_lo.update(part.get("lo", []))
        if "skill" in part:
            total_skills.add(part["skill"])
        rules = part.get("earn_rules", [])
        earned = sum(r.get("points", 0) for r in rules if isinstance(r.get("points"), int))
        if earned != part.get("points"):
            problems.append(
                (f"{here}.points", f"points is {part.get('points')} but earn_rules total {earned}")
            )
        ids = [r.get("id") for r in rules] + [r.get("id") for r in part.get("no_earn_rules", [])]
        if len(ids) != len(set(ids)):
            problems.append((f"{here}.earn_rules", "rule ids must be unique within a part"))
        for row_index, row in enumerate(part.get("evidence_rows", [])):
            source = sources.get(row.get("source"))
            rows = set(blk.row_numbers(source.get("blocks"))) if source else set()
            if source is None:
                problems.append(
                    (
                        f"{here}.evidence_rows[{row_index}]",
                        f"source {row.get('source')} does not exist",
                    )
                )
            elif row.get("row") not in rows:
                problems.append(
                    (
                        f"{here}.evidence_rows[{row_index}]",
                        f"row {row.get('row')} does not exist in source {row.get('source')}",
                    )
                )
    if set(frq.get("assessed_lo", [])) != total_lo and "assessed_lo" in frq:
        problems.append((f"{prefix}assessed_lo", "must equal the union of the parts' lo lists"))
    if set(frq.get("assessed_skills", [])) != total_skills and "assessed_skills" in frq:
        problems.append((f"{prefix}assessed_skills", "must equal the set of the parts' skills"))
    return problems


# ---------------------------------------------------------------------------
# Exam directories
# ---------------------------------------------------------------------------


@dataclass
class Records:
    root: Path
    partial: bool = False
    manifest: dict[str, Any] | None = None
    manifest_path: Path | None = None
    items: dict[Path, dict[str, Any]] = field(default_factory=dict)
    stimuli: dict[Path, dict[str, Any]] = field(default_factory=dict)
    frq: dict[str, Any] | None = None
    frq_path: Path | None = None
    broken: bool = False
    failed_items: int = 0
    failed_stimuli: int = 0


def _record(path: Path, schema: str, report: Report) -> dict[str, Any] | None:
    try:
        data = load_yaml(path)
    except LoadError as error:
        report.load_error(error)
        return None
    problems = schema_errors(schema, data)
    if problems:
        report.add_all(path, problems)
        return None
    return data


def _check_question(
    path: Path, item: dict[str, Any], root: Path, stimulus_blocks: Any, report: Report
) -> None:
    """Checks shared by exam items after resolving references and by topic drills."""
    slot = item["stimulus"]
    report.add_all(
        path,
        alignment_problems(
            item["unit"],
            item["topic"],
            item["lo"],
            item["ek"],
            item["skill_category"],
            item["skill"],
        ),
    )
    runner = item.get("runner_up")
    if runner and runner["option"] == item["key"]:
        report.add(path, "runner_up.option", "the runner-up cannot be the keyed option")
    for name in ("stem", "explanation"):
        report.add_all(path, blk.check_blocks(item[name], name, root))
    for letter, option in item["options"].items():
        report.add_all(path, blk.check_blocks(option, f"options.{letter}", root))
    if isinstance(slot, dict) and "blocks" in slot:
        report.add_all(path, blk.check_blocks(slot["blocks"], "stimulus.blocks", root))
        report.add_all(path, blk.check_unique_rows(slot["blocks"], "stimulus.blocks"))
    declared = set(item["artifacts"])
    present = blk.artifact_kinds(item["stem"], stimulus_blocks, *item["options"].values())
    if declared != present:
        report.add(
            path,
            "artifacts",
            f"declared {sorted(declared)} but the question shows {sorted(present)}",
        )


def _load_records(root: Path, report: Report, *, partial: bool = False) -> Records:
    records = Records(root, partial=partial)

    def attempt(path: Path, schema: str) -> dict[str, Any] | None:
        if (data := _record(path, schema, report)) is not None:
            return data
        records.broken = True
        if schema == "item":
            records.failed_items += 1
        elif schema == "stimulus":
            records.failed_stimuli += 1
        return None

    records.manifest_path = root / "manifest.yaml"
    if not partial or records.manifest_path.exists():
        records.manifest = attempt(records.manifest_path, "exam-manifest")
    for path in sorted((root / "items").glob("*.yaml")):
        data = attempt(path, "item")
        if data is not None:
            records.items[path] = data
    for path in sorted((root / "stimuli").glob("*.yaml")):
        data = attempt(path, "stimulus")
        if data is not None:
            records.stimuli[path] = data
    records.frq_path = root / "frq.yaml"
    if records.frq_path.exists():
        records.frq = attempt(records.frq_path, "frq")
    elif not partial:
        report.add(records.frq_path, "(file)", "missing: every exam needs a frq.yaml")
        records.broken = True
    return records


def _check_records(records: Records, report: Report) -> None:
    root = records.root
    exam = records.manifest["exam"] if records.manifest else None
    name = root.resolve().name  # "." has an empty name
    if exam is not None and exam != name:
        report.add(records.manifest_path, "exam", f"{exam!r} does not match directory {name!r}")
    exam_source = "manifest exam"
    if records.partial and exam is None:
        exam = name
        exam_source = "directory"
    stimuli = {data["id"]: (path, data) for path, data in records.stimuli.items()}
    for path, data in records.stimuli.items():
        if path.stem != data["id"]:
            report.add(path, "id", f"id {data['id']} does not match file name {path.name}")
        if exam and data["exam"] != exam:
            report.add(path, "exam", f"{data['exam']!r} does not match {exam_source} {exam!r}")
        report.add_all(path, blk.check_blocks(data["blocks"], "blocks", root))
        report.add_all(path, blk.check_unique_rows(data["blocks"], "blocks"))

    numbers: dict[int, Path] = {}
    users: dict[str, list[int]] = {}
    for path, item in records.items.items():
        number = item["number"]
        if not re.fullmatch(r"q\d{2,3}", path.stem) or int(path.stem[1:]) != number:
            report.add(path, "number", f"number {number} does not match file name {path.name}")
        if number in numbers:
            report.add(path, "number", f"number {number} is also used by {numbers[number].name}")
        numbers[number] = path
        if exam:
            if item["exam"] != exam:
                report.add(path, "exam", f"{item['exam']!r} does not match {exam_source} {exam!r}")
            if item["id"] != f"{exam}-q{number:02d}":
                report.add(path, "id", f"id {item['id']} should be {exam}-q{number:02d}")
        if item["bank"] != "exam":
            report.add(path, "bank", "exam records must use bank: exam")
        slot = item["stimulus"]
        set_id = item["set_id"]
        ref = slot["ref"] if isinstance(slot, dict) and "ref" in slot else None
        if set_id is not None and ref != set_id:
            report.add(path, "stimulus", f"set_id {set_id} requires stimulus: {{ref: {set_id}}}")
        if ref is not None:
            if set_id is None:
                report.add(path, "set_id", f"stimulus references {ref} but set_id is null")
            if ref not in stimuli:
                if not records.failed_stimuli:
                    report.add(
                        path,
                        "stimulus.ref" if set_id is None else "set_id",
                        f"no stimulus record {ref} (dangling set reference)",
                    )
            else:
                users.setdefault(ref, []).append(number)
        if (
            set_id is not None
            and set_id not in stimuli
            and ref != set_id
            and not records.failed_stimuli
        ):
            report.add(path, "set_id", f"no stimulus record {set_id} (dangling set reference)")
        stimulus_blocks = slot.get("blocks") if slot else None
        if ref in stimuli:
            stimulus_blocks = stimuli[ref][1]["blocks"]
        _check_question(path, item, root, stimulus_blocks, report)

    # An item that failed its schema is missing from `users` and `numbers`; checks that count
    # items would only echo that failure, so they wait until every item loads.
    all_items_loaded = records.failed_items == 0
    for ref, (path, _data) in stimuli.items():
        listed = users.get(ref, [])
        if not listed:
            if all_items_loaded:
                report.add(path, "id", f"no question uses stimulus {ref}")
        elif all_items_loaded:
            # Open slots may separate two drafted members, but another item may not.
            span = range(min(listed), max(listed) + 1)
            expected = sum(n in numbers for n in span) if records.partial else len(span)
            if len(listed) != expected:
                report.add(path, "id", f"questions of set {ref} must be consecutive, got {listed}")

    if records.manifest and all_items_loaded:
        expected = records.manifest["section1"]["question_count"]
        if not records.partial and sorted(numbers) != list(range(1, len(numbers) + 1)):
            report.add(
                root / "items", "number", f"question numbers must run 1..N, got {sorted(numbers)}"
            )
        if records.partial:
            for number, path in numbers.items():
                if number > expected:
                    report.add(path, "number", f"number {number} exceeds question_count {expected}")
        elif len(numbers) != expected:
            report.add(
                records.manifest_path,
                "section1.question_count",
                f"manifest says {expected} questions but {len(numbers)} item files exist",
            )
    if records.manifest:
        for section in ("section1", "section2"):
            report.add_all(
                records.manifest_path,
                blk.check_blocks(
                    records.manifest[section]["directions"], f"{section}.directions", root
                ),
            )

    if records.frq is not None:
        frq = records.frq
        if exam and frq["exam"] != exam:
            report.add(
                records.frq_path, "exam", f"{frq['exam']!r} does not match {exam_source} {exam!r}"
            )
        report.add_all(records.frq_path, frq_problems(frq, frq["parts"], root))
        for index, part in enumerate(frq["parts"]):
            report.add_all(
                records.frq_path, blk.check_blocks(part["prompt"], f"parts[{index}].prompt", root)
            )
            report.add_all(
                records.frq_path,
                blk.check_blocks(part["model_response"], f"parts[{index}].model_response", root),
            )


def _check_committed_package(
    records: Records, report: Report, records_ok: bool, note_uncompared: bool = False
) -> None:
    path = records.root / "package.json"
    if not path.exists():
        return
    problems = validate_package_file(path, report, base_dir=records.root)
    if problems:
        return
    if not records_ok or not (records.manifest and records.frq):
        if not note_uncompared:  # a directory run already reports the record errors
            return
        report.add(
            path,
            "(file)",
            "package.json was not compared with its records because the records have errors",
        )
        return
    stimuli = {data["id"]: data for data in records.stimuli.values()}
    items = sorted(records.items.values(), key=lambda item: item["number"])
    expected = pkg.build_package(records.manifest, items, stimuli, records.frq)
    committed = load_json(path)
    # layout is the assembler's hint for an inline stimulus (single or split); keep the committed
    # choice there so it is not reported as stale. Shared sets and stem-only questions are fixed.
    by_number = {q["number"]: q for q in committed["section1"]["questions"]}
    for question in expected["section1"]["questions"]:
        slot = question["stimulus"]
        mine = by_number.get(question["number"])
        if mine is not None and isinstance(slot, dict) and "blocks" in slot:
            question["layout"] = mine["layout"]
    if committed != expected:
        report.add(
            path,
            "(file)",
            "package.json is stale: it does not match a fresh assembly of the records "
            "(an item, stimulus, FRQ or manifest changed; regenerate package.json and exam_hash)",
        )


def validate_exam_dir(
    root: Path, report: Report, note_uncompared: bool = False, *, partial: bool = False
) -> None:
    """note_uncompared: say so at package.json when broken records prevent the stale check
    (used when package.json itself is the target, whose other errors are filtered out)."""
    report.checked.append(str(root))
    before = len(report.errors)
    # A committed package always requires a whole exam for the stale-package comparison.
    records = _load_records(root, report, partial=partial and not (root / "package.json").exists())
    if records.partial and not records.broken:
        if not (records.items or records.stimuli or records.frq or records.manifest):
            report.add(root, "(file)", "no exam records to validate")
    _check_records(records, report)
    _check_committed_package(
        records, report, records_ok=len(report.errors) == before, note_uncompared=note_uncompared
    )


# ---------------------------------------------------------------------------
# Packages
# ---------------------------------------------------------------------------


def package_problems(data: Any, schema: str, base_dir: Path | None) -> list[Problem]:
    """Schema violations, then referential checks if the shape is sound."""
    problems = schema_errors(schema, data)
    if problems:
        return problems
    problems = []
    for section in ("section1", "section2"):
        problems += [
            (f"{section}.{f}", m)
            for f, m in blk.check_blocks(data[section]["directions"], "directions", base_dir)
        ]
    section1 = data["section1"]
    stimuli = {}
    for index, stimulus in enumerate(section1["stimuli"]):
        if stimulus["id"] in stimuli:
            problems.append(
                (f"section1.stimuli[{index}].id", f"duplicate stimulus id {stimulus['id']}")
            )
        stimuli[stimulus["id"]] = stimulus
        problems += [
            (f"section1.stimuli[{index}].{f}", m)
            for f, m in blk.check_blocks(stimulus["blocks"], "blocks", base_dir)
        ]
    used: dict[str, list[int]] = {}
    numbers = []
    for index, question in enumerate(section1["questions"]):
        here = f"section1.questions[{index}]"
        number = question["number"]
        numbers.append(number)
        if number != index + 1:
            problems.append(
                (f"{here}.number", f"expected question number {index + 1}, got {number}")
            )
        if question["id"] != f"{data['exam']}-q{number:02d}":
            problems.append((f"{here}.id", f"id should be {data['exam']}-q{number:02d}"))
        slot = question["stimulus"]
        ref = slot["ref"] if isinstance(slot, dict) and "ref" in slot else None
        if ref is not None:
            if ref not in stimuli:
                problems.append((f"{here}.stimulus.ref", f"no stimulus {ref} in section1.stimuli"))
            else:
                used.setdefault(ref, []).append(number)
        # layout is a rendering hint: a shared set is always split, a question with no stimulus is
        # always single, and an inline stimulus (a log or a table, say) may go either way.
        if ref is not None:
            allowed = ("split",)
        elif isinstance(slot, dict) and "blocks" in slot:
            allowed = ("single", "split")
        else:
            allowed = ("single",)
        if question["layout"] not in allowed:
            problems.append(
                (
                    f"{here}.layout",
                    f"layout should be {' or '.join(allowed)}, got {question['layout']}",
                )
            )
        for name in ("stem",):
            problems += [
                (f"{here}.{f}", m) for f, m in blk.check_blocks(question[name], name, base_dir)
            ]
        for letter, option in question["options"].items():
            problems += [
                (f"{here}.{f}", m)
                for f, m in blk.check_blocks(option, f"options.{letter}", base_dir)
            ]
        if isinstance(slot, dict) and "blocks" in slot:
            problems += [
                (f"{here}.{f}", m)
                for f, m in blk.check_blocks(slot["blocks"], "stimulus.blocks", base_dir)
            ]
    for sid in stimuli:
        if sid not in used:
            problems.append(("section1.stimuli", f"stimulus {sid} is not used by any question"))
    section2 = data["section2"]
    problems += frq_problems({"sources": section2["sources"]}, [], base_dir, prefix="section2.")
    parts = section2["parts"]
    for index, part in enumerate(parts):
        problems += [
            (f"section2.parts[{index}].{f}", m)
            for f, m in blk.check_blocks(part["prompt"], "prompt", base_dir)
        ]
    seen = set()
    for index, part in enumerate(parts):
        key = (part["part"], part["sub"])
        if key in seen:
            problems.append((f"section2.parts[{index}]", f"duplicate part {part_label(part)}"))
        seen.add(key)
    if "answers" in data:
        problems += _answers_problems(data, base_dir)
    return problems


def _answers_problems(data: dict[str, Any], base_dir: Path | None) -> list[Problem]:
    problems: list[Problem] = []
    answers = data["answers"]
    expected = [q["number"] for q in data["section1"]["questions"]]
    for name in ("keys", "explanations", "alignment"):
        got = [row["number"] for row in answers[name]]
        if got != expected:
            problems.append((f"answers.{name}", f"question numbers {got} do not match {expected}"))
    for index, row in enumerate(answers["explanations"]):
        problems += [
            (f"answers.explanations[{index}].{f}", m)
            for f, m in blk.check_blocks(row["explanation"], "explanation", base_dir)
        ]
    for index, part in enumerate(answers["scoring"]["parts"]):
        problems += [
            (f"answers.scoring.parts[{index}].{f}", m)
            for f, m in blk.check_blocks(part["model_response"], "model_response", base_dir)
        ]
    for index, row in enumerate(answers["alignment"]):
        problems += alignment_problems(
            row["unit"],
            row["topic"],
            row["lo"],
            row["ek"],
            row["skill_category"],
            row["skill"],
            prefix=f"answers.alignment[{index}].",
        )
    scoring = answers["scoring"]
    visible = [(p["part"], p["sub"], p["points"]) for p in data["section2"]["parts"]]
    scored = [(p["part"], p["sub"], p["points"]) for p in scoring["parts"]]
    if visible != scored:
        problems.append(("answers.scoring.parts", "parts and points must match section2.parts"))
    frq_view = {
        "sources": data["section2"]["sources"],
        "assessed_lo": scoring["assessed_lo"],
        "assessed_skills": scoring["assessed_skills"],
    }
    problems += [
        (f"answers.scoring.{f}" if f.startswith("parts") or f.startswith("assessed") else f, m)
        for f, m in frq_problems(frq_view, scoring["parts"], base_dir, prefix="")
        if not f.startswith("sources")
    ]
    return problems


def validate_package_file(
    path: Path, report: Report, schema: str = "exam-package", base_dir: Path | None = None
) -> list[Problem]:
    try:
        data = load_json(path)
    except LoadError as error:
        report.load_error(error)
        return [("(file)", error.message)]
    problems = package_problems(data, schema, base_dir)
    report.add_all(path, problems)
    if not problems and schema == "exam-package":
        stripped = pkg.question_part(data)
        extra = package_problems(stripped, "exam-package-questions", base_dir)
        report.add_all(path, [(f"(question-only) {f}", m) for f, m in extra])
        problems += extra
    return problems


# ---------------------------------------------------------------------------
# Samples
# ---------------------------------------------------------------------------


def _exam_sample_dirs(spec: dict[str, Any]) -> list[str]:
    return [entry["file"] for entry in spec["samples"] if entry["schema"] == "exam"]


def _needs_verdict(relative: str, exam_dirs: list[str]) -> bool:
    """A file under a samples directory needs a verdict unless it supports another sample."""
    if any(relative.startswith(directory + "/") for directory in exam_dirs):
        return False  # part of an exam-directory sample
    return "figures" not in relative.split("/")[:-1]  # an SVG a package sample points at


def validate_samples(root: Path, report: Report) -> None:
    """Give every sample under a samples directory its expected verdict."""
    report.checked.append(str(root))
    verdict_path = root / SAMPLES_VERDICTS
    try:
        spec = load_json(verdict_path)
    except LoadError as error:
        report.load_error(error)
        return
    problems = _verdict_file_problems(spec)
    if problems:
        report.add_all(verdict_path, problems)
        return
    listed = {entry["file"] for entry in spec["samples"]}
    exam_dirs = _exam_sample_dirs(spec)
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if (
            path.is_file()
            and relative != SAMPLES_VERDICTS
            and relative not in listed
            and _needs_verdict(relative, exam_dirs)
        ):
            report.add(verdict_path, "samples", f"{relative} has no expected verdict")
    for entry in spec["samples"]:
        sample = root / entry["file"]
        if entry["schema"] == "exam":
            _exam_sample_verdict(sample, entry, report, verdict_path)
            continue
        if not sample.is_file():
            report.add(verdict_path, "samples", f"{entry['file']} is listed but missing")
            continue
        inner = Report()
        base_dir = sample.parent if entry.get("check_files") else None
        problems = validate_package_file(sample, inner, schema=entry["schema"], base_dir=base_dir)
        if entry["valid"] and problems:
            report.errors.extend(inner.errors)
            report.add(sample, "(verdict)", "expected valid but it was rejected")
        elif not entry["valid"]:
            if not problems:
                report.add(sample, "(verdict)", "expected invalid but it was accepted")
            elif not any(f.startswith(entry["error_field"]) for f, _ in problems):
                got = ", ".join(sorted({f for f, _ in problems}))
                report.add(
                    sample,
                    "(verdict)",
                    f"rejected, but not at {entry['error_field']!r} (got {got})",
                )


def _exam_sample_verdict(
    sample: Path, entry: dict[str, Any], report: Report, verdict_path: Path
) -> None:
    """An exam directory used as a sample (records plus a committed package.json)."""
    if not (sample / "manifest.yaml").is_file():
        report.add(
            verdict_path, "samples", f"{entry['file']} is listed but is not an exam directory"
        )
        return
    inner = Report()
    validate_exam_dir(sample, inner)
    if entry["valid"] and inner.errors:
        report.errors.extend(inner.errors)
        report.add(sample, "(verdict)", "expected valid but it was rejected")
    elif not entry["valid"]:
        if not inner.errors:
            report.add(sample, "(verdict)", "expected invalid but it was accepted")
            return
        wanted = f"{sample / entry['error_file']}: {entry['error_field']}"
        if not any(error.startswith(wanted) for error in inner.errors):
            report.add(
                sample,
                "(verdict)",
                f"rejected, but not at {entry['error_file']}: {entry['error_field']}",
            )


def _verdict_file_problems(spec: Any) -> list[Problem]:
    if not isinstance(spec, dict) or not isinstance(spec.get("samples"), list):
        return [("samples", "verdicts.json must hold a samples list")]
    problems: list[Problem] = []
    for index, entry in enumerate(spec["samples"]):
        here = f"samples[{index}]"
        if not isinstance(entry, dict):
            problems.append((here, "must be an object"))
            continue
        if not isinstance(entry.get("file"), str):
            problems.append((f"{here}.file", "missing"))
        if entry.get("schema") not in SAMPLE_SCHEMAS:
            problems.append((f"{here}.schema", f"must be one of {', '.join(SAMPLE_SCHEMAS)}"))
        if "check_files" in entry and not isinstance(entry["check_files"], bool):
            problems.append((f"{here}.check_files", "must be true or false"))
        if not isinstance(entry.get("valid"), bool):
            problems.append((f"{here}.valid", "must be true or false"))
        elif not entry["valid"]:
            if not isinstance(entry.get("error_field"), str):
                problems.append(
                    (f"{here}.error_field", "invalid samples name the field that fails")
                )
            if entry.get("schema") == "exam" and not isinstance(entry.get("error_file"), str):
                problems.append(
                    (f"{here}.error_file", "invalid exam samples name the file that fails")
                )
    return problems


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def _classify_file(path: Path) -> str | None:
    name = path.name
    if name == "manifest.yaml":
        return "exam-manifest"
    if name == "frq.yaml":
        return "frq"
    if name == "package.json":
        return "exam-package"
    if path.parent.name == "items" and path.suffix == ".yaml":
        return "item"
    if path.parent.name == "stimuli" and path.suffix == ".yaml":
        return "stimulus"
    return None


def _sample_entry(path: Path) -> dict[str, Any] | None:
    """The verdict entry for a file inside a samples directory, if it is listed."""
    for directory in (path.parent, path.parent.parent):
        verdicts = directory / SAMPLES_VERDICTS
        if verdicts.is_file():
            try:
                spec = load_json(verdicts)
            except LoadError:
                return None
            relative = path.relative_to(directory).as_posix()
            for entry in spec.get("samples", []) if isinstance(spec, dict) else []:
                if isinstance(entry, dict) and entry.get("file") == relative:
                    return entry
    return None


def _inside_samples(candidate: Path, top: Path) -> bool:
    """True when a directory from `candidate`'s parent up to `top` holds a verdicts file."""
    parent = candidate.parent
    while True:
        if (parent / SAMPLES_VERDICTS).exists():
            return True
        if parent == top or top not in parent.parents:
            return False
        parent = parent.parent


def _find_targets(path: Path) -> tuple[list[Path], list[Path]]:
    exams: list[Path] = []
    samples: list[Path] = []
    if (path / "manifest.yaml").exists():
        return [path], []
    if (path / SAMPLES_VERDICTS).exists():
        return [], [path]
    for candidate in sorted(path.rglob("manifest.yaml")):
        if not _inside_samples(candidate.parent, path):  # exam samples are checked by verdict
            exams.append(candidate.parent)
    for candidate in sorted(path.rglob(SAMPLES_VERDICTS)):
        samples.append(candidate.parent)
    return exams, samples


def _exam_root(path: Path) -> Path | None:
    """The exam directory a record file belongs to, if its manifest is there."""
    for root in (path.parent, path.parent.parent):
        if (root / "manifest.yaml").is_file():
            return root
    return None


def validate_drills(path: Path, report: Report) -> drill_bank.Topics:
    topics: drill_bank.Topics = {}
    for topic, files in drill_bank.discover(path, report.errors).items():
        items = topics[topic] = {}
        for source in files:
            report.checked.append(str(source))
            item = _record(source, "item", report)
            if item is not None:
                items[source] = item
                blocks = (item["stimulus"] or {}).get("blocks")
                _check_question(source, item, topic, blocks, report)
        if len(items) == len(files):
            drill_bank.check_topic(topic, items, report.errors)
    drill_bank.check_balance(topics, report.errors)
    return topics


def validate_path(path: Path, report: Report) -> None:
    if drill_bank.bank_root(path) is not None:
        validate_drills(path, report)
        return
    plan = path / "plan.json" if path.is_dir() else path
    if plan.name == "plan.json" and plan.is_file():
        report.checked.append(str(path))
        try:
            package_from_plan(plan.parent)
        except LoadError as error:
            report.load_error(error)
        except ValueError as error:
            for diagnostic in str(error).splitlines():
                report.errors.append(f"{path}: {diagnostic}")
        return
    if path.is_file():
        entry = _sample_entry(path)
        if entry is not None and entry.get("schema") != "exam":
            report.checked.append(str(path))
            base_dir = path.parent if entry.get("check_files") else None
            validate_package_file(path, report, schema=entry["schema"], base_dir=base_dir)
            return
        schema = _classify_file(path)
        if schema is None:
            report.add(path, "(file)", "not a record file (manifest, frq, item, stimulus, package)")
            return
        report.checked.append(str(path))
        root = _exam_root(path)
        if root is not None:
            # A record file is judged inside its exam: figure files, ids that must agree with the
            # manifest and a package.json that must match its records all need the siblings.
            inner = Report()
            validate_exam_dir(root, inner, note_uncompared=path.name == "package.json")
            report.errors.extend(e for e in inner.errors if e.startswith(f"{path}:"))
            return
        if schema == "exam-package":
            validate_package_file(path, report, base_dir=path.parent)
            return
        try:
            data = load_any(path)
        except LoadError as error:
            report.load_error(error)
            return
        report.add_all(path, schema_errors(schema, data))
        if schema == "item" and isinstance(data, dict) and data.get("bank") == "drill":
            report.add(path, "bank", "topic drill records belong under study/drills")
        return
    if not path.is_dir():
        report.add(path, "(file)", "no such file or directory")
        return
    exams, samples = _find_targets(path)
    if not exams and not samples:
        report.add(path, "(file)", "nothing to validate: no exam directory or samples directory")
    for exam in exams:
        validate_exam_dir(exam, report)
    for sample_dir in samples:
        validate_samples(sample_dir, report)


def main(argv: list[str], *, partial: bool = False) -> int:
    if not argv:
        print("usage: apcy validate <path> [<path> ...]", file=sys.stderr)
        return 2
    report = Report()
    for argument in argv:
        path = Path(argument)
        if partial:
            validate_exam_dir(path, report, partial=True)
        else:
            validate_path(path, report)
    for error in report.errors:
        print(error, file=sys.stderr)
    if report.errors:
        print(f"apcy validate: {len(report.errors)} problem(s)", file=sys.stderr)
        return 1
    print(f"apcy validate: ok ({len(report.checked)} target(s))")
    for target in report.checked:
        print(f"  {target}")
    return 0
