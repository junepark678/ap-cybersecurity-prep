"""Standalone SAT module packets and write-once blind solve evidence."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy import sat_items as I  # noqa: E741
from apcy.bc_ledger import model_identity
from apcy.bc_solves import SolveError, atomic_write, digest, locked, yaml_bytes
from apcy.blueprint import schema_violations
from apcy.package import canonical_json, sha256_hex
from apcy.sat_evidence import blueprint_hash, slot_hash
from apcy.svg_safe import FigureProblem, check_svg, read_figure
from apcy.versioned import numeric_key_value
from apcy.yamlio import load_json_text, load_yaml, load_yaml_text

VERSION = 1
SOLVER_LINES = {"gpt-astra", "gpt-luna", "gpt-sol", "gpt-terra"}
BANDS = ("easy", "medium", "hard")
ISSUE_KINDS = (
    "ambiguity",
    "accessibility",
    "clue",
    "duplicate",
    "figure",
    "scope",
    "time",
    "other",
)
ANSWER_FIELDS = ("answer", "reasoning", "elapsed_seconds", "time_kind", "blind_band", "issues")
SOLVER_INSTRUCTIONS = """# Blind solve return instructions

Solve every question independently from this packet. Return this YAML table, preserving
`schema_version`, `packet_sha256`, every question number, and the `signature` object. Fill each
answer row with exactly these fields: `answer`, `reasoning`, `elapsed_seconds`, `time_kind`,
`blind_band`, and `issues`. Quote every answer as a YAML string: use A through D for a choice, or
the numeric entry for a numeric response. Give concise reasoning (1–500 characters), elapsed whole
seconds from 1 to 7200, `time_kind` as `measured` or `estimated`, and `blind_band` as `easy`,
`medium`, or `hard`. Use `issues: []` when there are none; otherwise each issue has a `kind` from
`ambiguity`, `accessibility`, `clue`, `duplicate`, `figure`, `scope`, `time`, or `other`, and a
short `detail` (1–500 characters). Put your assigned registered model ID in `signature.model` and
set `signature.blind: true`. Do not add fields. Do not seek or use module, student, author, key,
answer, rationale, or other solver material outside this packet.
"""

# The facts from the project's Math reference sheet (app/src/text/reference.ts).
REFERENCE = r"""# Math reference sheet

| Quantity | Formula or fact |
|---|---|
| Rectangle area | \(\ell w\) |
| Triangle area | \(\frac{1}{2}bh\), where \(h\) is perpendicular to the base |
| Circle area | \(\pi r^2\) |
| Circle circumference | \(2\pi r\) |
| Right triangle | \(a^2 + b^2 = c^2\), where \(c\) is the hypotenuse |
| 30°, 60°, 90° triangle | Opposite sides \(x\), \(x\sqrt{3}\), \(2x\), respectively |
| 45°, 45°, 90° triangle | Legs \(s\) and hypotenuse \(s\sqrt{2}\) |
| Rectangular prism volume | \(\ell wh\) |
| Cylinder volume | \(\pi r^2h\) |
| Sphere volume | \(\frac{4}{3}\pi r^3\) |
| Cone volume | \(\frac{1}{3}\pi r^2h\) |
| Rectangular pyramid volume | \(\frac{1}{3}\ell wh\) |
| Full turn | 360° or \(2\pi\) radians |
| Interior angles of a triangle | Sum to 180° |
"""


def _require_clean(problems: list) -> None:
    if problems:
        raise SolveError("\n".join(map(str, B.sort_violations(problems))))


def _actor(model: object) -> dict[str, str]:
    identity = model_identity(model) if isinstance(model, str) else None
    if identity is None:
        raise SolveError(f"unregistered model {model!r}")
    line, family = identity
    return {"model": model, "line": line, "family": family}


@dataclass(frozen=True)
class Question:
    slot: dict
    item: dict
    item_hash: str
    slot_hash: str
    author: dict

    @property
    def binding(self) -> dict:
        return {
            "item": self.slot["id"],
            "item_hash": self.item_hash,
            "slot_hash": self.slot_hash,
        }


@dataclass(frozen=True)
class SolveModule:
    repo: Path
    form: str
    module: dict
    base: Path
    questions: tuple[Question, ...]

    @classmethod
    def load(
        cls,
        form: str,
        module_id: str,
        *,
        repo: Path = B.REPO,
        blueprints: Path = B.BLUEPRINT_DIR,
        items: Path = I.ITEMS_DIR,
        reviews: Path = Path("reviews/sat"),
    ) -> SolveModule:
        if form not in {f"sat-{n}" for n in range(1, K.FORMS + 1)}:
            raise SolveError(f"{form!r}: unknown SAT form")
        blueprint_path = repo / blueprints / f"{form}.yaml"
        record = load_yaml(blueprint_path)
        _require_clean(B.check_form(record, stem=form, spec_root=repo))
        module = next((m for m in record["modules"] if m["id"] == module_id), None)
        if module is None:
            raise SolveError(f"{form}: unknown module {module_id!r}")
        base = repo / items / form
        missing = [s["id"] for s in module["slots"] if not (base / f"{s['id']}.yaml").is_file()]
        if missing:
            raise SolveError(f"{form}/{module_id}: incomplete module, missing {', '.join(missing)}")

        ledger_path = repo / reviews / form / "drafts.yaml"
        ledger = load_yaml(ledger_path)
        _require_clean(schema_violations(ledger_path, "sat-review-drafts", ledger))
        if (ledger["form"], ledger["revision"], ledger["blueprint_hash"]) != (
            form,
            record["blueprint_version"],
            blueprint_hash(record),
        ):
            raise SolveError(f"{ledger_path}: drafts ledger is for a different blueprint")
        rows = {row["item"]: row for row in ledger["rows"]}
        if len(rows) != len(ledger["rows"]):
            raise SolveError(f"{ledger_path}: duplicate drafts ledger rows")
        questions = []
        for slot in module["slots"]:
            name = slot["id"]
            item, problems = I.load_item(base / f"{name}.yaml")
            _require_clean(problems)
            if item["id"] != name or item["form"] != form:
                raise SolveError(f"{name}: source item id or form differs from the slot")
            _require_clean(I.check_item(item, module, slot, base))
            item_digest = I.item_hash(item, base)
            slot_digest = slot_hash(record, module, slot)
            row = rows.get(name)
            if row is None or (row["item_hash"], row["slot_hash"], row["response_format"]) != (
                item_digest,
                slot_digest,
                slot["format"],
            ):
                raise SolveError(f"{name}: missing or stale drafts item hash, slot hash or format")
            author = _actor(row["author"]["model"])
            original = item["provenance"]["author"]
            if author != row["author"] or _actor(original["model"])["family"] != original["family"]:
                raise SolveError(f"{name}: author identity differs from the registry")
            questions.append(Question(slot, item, item_digest, slot_digest, author))
        return cls(repo.resolve(), form, module, base, tuple(questions))

    @cached_property
    def student_files(self) -> dict[str, bytes]:
        files = {}
        title = "Reading and Writing" if self.module["section"] == "rw" else "Math"
        lines = [f"# {title}"]
        tools = self.module["tools"]
        if tools["calculator"]["mode"] == "switchable":
            lines.append("You may use an offline scientific or graphing calculator without CAS.")
        else:
            lines.append("Calculator unavailable.")
        if tools["reference"]:
            files["reference.md"] = REFERENCE.encode()
            lines.append("[Math reference sheet](reference.md)")
        if self.module["section"] == "math":
            lines.append(
                "Enter a whole number, decimal or fraction for a numeric response. Use up to "
                "five characters, or six with a leading minus sign. If the exact decimal will "
                "not fit, enter as many digits as fit, truncated or rounded."
            )
        for question in self.questions:
            number = question.slot["number"]
            item = question.item
            lines.append(f"## Question {number}")
            blocks = I.passage_blocks(item, self.base) if "passage" in item else []
            blocks += I.stem_blocks(item, self.base)
            for block in blocks:
                if block["type"] == "figure":
                    figure_path = f"figures/q{number:02d}.svg"
                    files[figure_path] = _student_svg(self.base, block)
                    lines.append(f"![{block['alt']}]({figure_path})\n\n{block['long_description']}")
                else:
                    lines.append(_render_block(block))
            if question.slot["format"] == "choice-4":
                lines.extend(f"**{letter}.** {item['options'][letter]}" for letter in I.LETTERS)
            else:
                lines.append("Numeric response.")
        files["questions.md"] = ("\n\n".join(lines) + "\n").encode()
        files["solver-instructions.md"] = SOLVER_INSTRUCTIONS.encode()
        return files

    @cached_property
    def source_sha256(self) -> str:
        """Bind source rows and rendered content while keeping their metadata off the packet."""
        return sha256_hex(
            {
                "schema_version": VERSION,
                "form": self.form,
                "module": self.module["id"],
                "questions": [
                    {**q.binding, "author": q.author, "provenance": q.item["provenance"]["author"]}
                    for q in self.questions
                ],
                "student_files": {name: digest(data) for name, data in self.student_files.items()},
            }
        )

    def solver(self, model: object) -> dict[str, str]:
        actor = _actor(model)
        if actor["line"] not in SOLVER_LINES:
            raise SolveError(f"{model}: solver must be from an approved GPT line")
        for question in self.questions:
            original = question.item["provenance"]["author"]
            if actor["line"] in (question.author["line"], _actor(original["model"])["line"]):
                raise SolveError(f"{question.slot['id']}: solver line equals an author line")
        return actor

    def packet_sha256(self, actor: dict) -> str:
        return sha256_hex({"source_sha256": self.source_sha256, "solver": actor})


def _student_svg(base: Path, block: dict) -> bytes:
    try:
        data = read_figure(base, block["src"])
        check_svg(data, block["src"])
    except FigureProblem as error:
        raise SolveError(f"{block['src']}: {error}") from error
    if digest(data) != block["sha256"]:
        raise SolveError(f"{block['src']}: figure changed while constructing the packet")
    root = ET.fromstring(data)
    for element in root.iter():
        for name in list(element.attrib):
            if name.startswith("data-"):
                # Read-back metadata can expose an unlabelled value or function expression.
                del element.attrib[name]
    # Register the default namespace only for serialization, then restore ElementTree's global
    # namespace map so other serializers in the process retain their own prefixes.
    namespace_map = ET._namespace_map.copy()
    try:
        ET.register_namespace("", "http://www.w3.org/2000/svg")
        result = ET.tostring(root, encoding="utf-8") + b"\n"
    finally:
        ET._namespace_map.clear()
        ET._namespace_map.update(namespace_map)
    try:
        check_svg(result, block["src"])
    except FigureProblem as error:
        raise SolveError(f"{block['src']}: stripped packet figure is invalid: {error}") from error
    return result


def _render_block(block: dict) -> str:
    kind = block["type"]
    if kind == "paragraph":
        return block["text"]
    if kind == "math-inline":
        return f"\\({block['tex']}\\)"
    if kind == "math-display":
        return f"\\[\n{block['tex']}\n\\]"
    if kind == "table":
        columns = block["columns"]
        rows = [columns, ["---"] * len(columns), *block["rows"]]
        lines = ["| " + " | ".join(cell.replace("|", r"\|") for cell in row) + " |" for row in rows]
        return "\n".join(lines) + "\n\n" + block["alt"]
    raise SolveError(f"unsupported student-view block {kind!r}")


def _outside(repo: Path, path: Path) -> Path:
    target = path.resolve()
    if path.is_symlink() or target.is_relative_to(repo):
        raise SolveError(f"{path}: use a non-symlink path outside the checkout")
    return target


def _write_bundle(target: Path, files: dict[str, bytes]) -> None:
    """Publish all of a packet or all of a seal together, without replacing an earlier bundle."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with locked(target.parent):
        if target.exists() or target.is_symlink():
            raise SolveError(f"{target}: already exists")
        with tempfile.TemporaryDirectory(prefix=f".{target.name}-", dir=target.parent) as staging:
            bundle = Path(staging) / "bundle"
            bundle.mkdir()
            for name, data in files.items():
                path = bundle / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(data)
            bundle.rename(target)


def packet(source: SolveModule, model: str, output: Path) -> Path:
    target = _outside(source.repo, output)
    actor = source.solver(model)
    packet_hash = source.packet_sha256(actor)
    table = {
        "schema_version": VERSION,
        "packet_sha256": packet_hash,
        "signature": {"model": None, "blind": None},
        "answers": [
            {"number": q.slot["number"], **dict.fromkeys(ANSWER_FIELDS)} for q in source.questions
        ],
    }
    files = {**source.student_files, "answers.yaml": yaml_bytes(table)}
    file_hashes = {name: digest(data) for name, data in files.items()}
    files["manifest.json"] = _json_bytes({"packet_sha256": packet_hash, "files": file_hashes})
    _write_bundle(target, files)
    return target


def _json_bytes(data: Any) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def _short_text(value: object, limit: int) -> bool:
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit


def _valid_entry(answer: str, response_format: str) -> bool:
    if response_format == "choice-4":
        return answer in I.LETTERS
    return len(answer.removeprefix("-")) <= 5 and numeric_key_value(answer) is not None


def _checked_answers(source: SolveModule, actor: dict, path: Path, data: bytes) -> dict[int, dict]:
    table = load_yaml_text(data.decode("utf-8"), path)
    if (
        not isinstance(table, dict)
        or table.keys() != {"schema_version", "packet_sha256", "signature", "answers"}
        or type(table["schema_version"]) is not int
        or table["schema_version"] != VERSION
    ):
        raise SolveError(f"{path}: expected a version {VERSION} packet answer table")
    if table["packet_sha256"] != source.packet_sha256(actor):
        raise SolveError(f"{path}: stale or mismatched packet hash for this module and model")
    signature = table["signature"]
    if (
        not isinstance(signature, dict)
        or signature.keys() != {"model", "blind"}
        or signature["model"] != actor["model"]
        or signature["blind"] is not True
    ):
        raise SolveError(f"{path}: the assigned model must sign and attest to a blind solve")
    if not isinstance(table["answers"], list):
        raise SolveError(f"{path}: expected a list of answers")
    expected = {q.slot["number"]: q.slot["format"] for q in source.questions}
    answers = {}
    for entry in table["answers"]:
        if not isinstance(entry, dict) or entry.keys() != {"number", *ANSWER_FIELDS}:
            raise SolveError(f"{path}: each answer must use the packet's answer fields")
        number = entry["number"]
        if type(number) is not int or number not in expected or number in answers:
            raise SolveError(f"{path}: unexpected or duplicate question number {number!r}")
        label = f"{path}: question {number}"
        answer = entry["answer"]
        if not isinstance(answer, str) or not _valid_entry(answer, expected[number]):
            raise SolveError(f"{label}: expected a quoted {expected[number]} answer")
        if not _short_text(entry["reasoning"], 500):
            raise SolveError(f"{label}: expected 1 to 500 characters of reasoning")
        seconds = entry["elapsed_seconds"]
        if type(seconds) is not int or not 1 <= seconds <= 7200:
            raise SolveError(f"{label}: elapsed_seconds must be an integer from 1 to 7200")
        if entry["time_kind"] not in ("measured", "estimated") or entry["blind_band"] not in BANDS:
            raise SolveError(f"{label}: give a time kind (measured or estimated) and a blind band")
        issues = entry["issues"]
        if not isinstance(issues, list) or any(
            not isinstance(issue, dict)
            or issue.keys() != {"kind", "detail"}
            or issue["kind"] not in ISSUE_KINDS
            or not _short_text(issue["detail"], 500)
            for issue in issues
        ):
            raise SolveError(f"{label}: give an issue list with a recognized kind and short detail")
        answers[number] = entry
    if missing := expected.keys() - answers.keys():
        numbers = ", ".join(map(str, sorted(missing)))
        raise SolveError(f"{path}: missing answers for questions {numbers}")
    return answers


def _seal_record(source: SolveModule, actor: dict, data: bytes) -> dict:
    return {
        "schema_version": VERSION,
        "form": source.form,
        "module": source.module["id"],
        "source_sha256": source.source_sha256,
        "packet_sha256": source.packet_sha256(actor),
        "solver": actor,
        "answers_sha256": digest(data),
    }


def seal(source: SolveModule, model: str, answers: Path, store: Path) -> Path:
    """Persist the signed bytes and their seal before the comparison command can use them."""
    actor = source.solver(model)
    data = _outside(source.repo, answers).read_bytes()
    _checked_answers(source, actor, answers, data)
    record = _seal_record(source, actor, data)
    module_store = store / source.form / source.module["id"] / source.source_sha256
    target = _outside(source.repo, module_store / actor["line"])
    _write_bundle(target, {"answers.yaml": data, "seal.json": _json_bytes(record)})
    return target / "seal.json"


def _verified_table(source: SolveModule, path: Path) -> tuple[dict, dict[int, dict]]:
    path = _outside(source.repo, path)
    if path.name != "seal.json":
        raise SolveError(f"{path}: expected a seal.json from the seal command")
    record = load_json_text(path.read_text(encoding="utf-8"), path)
    if not isinstance(record, dict) or not isinstance(record.get("solver"), dict):
        raise SolveError(f"{path}: invalid seal shape")
    actor = source.solver(record["solver"].get("model"))
    if record.get("source_sha256") != source.source_sha256 or path.parent.name != actor["line"]:
        raise SolveError(f"{path}: stale or mismatched module source or solver line")
    answers_path = _outside(source.repo, path.with_name("answers.yaml"))
    data = answers_path.read_bytes()
    expected = _seal_record(source, actor, data)
    if canonical_json(record) != canonical_json(expected):
        raise SolveError(f"{path}: seal does not verify against source, identity and answer table")
    return record, _checked_answers(source, actor, answers_path, data)


def _grade_numeric(source: SolveModule, entries: list[tuple[str, list[str]]]) -> list[bool]:
    if not entries:
        return []
    grader = (source.repo / "app/src/contracts/numeric-entry.ts").as_uri()
    script = """
        import fs from "node:fs";
        const { gradeEntry } = await import(process.argv[1]);
        const entries = JSON.parse(fs.readFileSync(0, "utf8"));
        console.log(JSON.stringify(entries.map(([answer, key]) => gradeEntry(answer, key))));
    """
    if shutil.which("node") is None:
        raise SolveError("SPR comparison needs Node with TypeScript support (app/package.json)")
    result = subprocess.run(
        ["node", "--input-type=module", "-e", script, grader],
        input=json.dumps(entries),
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise SolveError(f"SAT numeric grader failed: {result.stderr.strip()}")
    grades = json.loads(result.stdout)
    if len(grades) != len(entries) or any(g not in ("correct", "incorrect") for g in grades):
        raise SolveError("SAT numeric grader returned an unexpected result")
    return [grade == "correct" for grade in grades]


def compare(source: SolveModule, seals: list[Path]) -> dict:
    if len(seals) != 2:
        raise SolveError("comparison requires two sealed answer tables for the module")
    tables = [_verified_table(source, path) for path in seals]
    tables.sort(key=lambda table: table[0]["solver"]["line"])
    if tables[0][0]["solver"]["line"] == tables[1][0]["solver"]["line"]:
        raise SolveError("comparison requires two distinct solver lines")
    record_fields = ("answer", "reasoning", "elapsed_seconds", "time_kind", "blind_band", "issues")
    signatures = [
        canonical_json(
            [
                {"number": number, **{field: entry[field] for field in record_fields}}
                for number, entry in sorted(answers.items())
            ]
        )
        for _, answers in tables
    ]
    if signatures[0] == signatures[1]:
        raise SolveError("duplicate normalized answer records across solver tables")
    # Both complete tables have verified before any answer is graded against an author key.
    numeric = iter(
        _grade_numeric(
            source,
            [
                (answers[q.slot["number"]]["answer"], q.item["key"])
                for q in source.questions
                if q.slot["format"] == "spr"
                for _, answers in tables
            ],
        )
    )
    rows = []
    for q in source.questions:
        slot = q.slot
        key = q.item["key"]
        solves = []
        for record, answers in tables:
            entry = answers[slot["number"]]
            agrees = next(numeric) if slot["format"] == "spr" else entry["answer"] == key
            solves.append(
                {
                    **entry,
                    "solver": record["solver"],
                    "sealed_sha256": record["answers_sha256"],
                    "agrees": agrees,
                }
            )
        rows.append(
            {
                **q.binding,
                "response_format": slot["format"],
                "author": q.author,
                "author_key": key,
                "target_seconds": slot["seconds"],
                "planned_band": slot["difficulty"],
                "has_other_family": any(
                    s["solver"]["family"] != q.author["family"] for s in solves
                ),
                "solves": solves,
            }
        )
    return {
        "schema_version": VERSION,
        "form": source.form,
        "module": source.module["id"],
        "source_sha256": source.source_sha256,
        "seals": [record for record, _ in tables],
        "rows": rows,
    }


def import_solves(source: SolveModule, seals: list[Path]) -> dict:
    """Project current verified evidence onto draft solve fields for a later ledger import."""
    report = compare(source, seals)
    rows = []
    for row in report["rows"]:
        solves = [
            {
                "solver": solve["solver"],
                "blind": True,
                "item_hash": row["item_hash"],
                "sealed_sha256": solve["sealed_sha256"],
                "answer": solve["answer"],
                "seconds": solve["elapsed_seconds"],
                "agrees": solve["agrees"],
            }
            for solve in row["solves"]
        ]
        rows.append(
            {
                "item": row["item"],
                "item_hash": row["item_hash"],
                "slot_hash": row["slot_hash"],
                "time_kinds": {s["solver"]["line"]: s["time_kind"] for s in row["solves"]},
                "solves": solves,
            }
        )
    return {**report, "comparison_sha256": sha256_hex(report), "rows": rows}


def write_result(source: SolveModule, path: Path, result: dict) -> Path:
    target = _outside(source.repo, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with locked(target.parent):
        if target.exists() or target.is_symlink():
            raise SolveError(f"{target}: already exists")
        atomic_write(target, _json_bytes(result))
    return target
