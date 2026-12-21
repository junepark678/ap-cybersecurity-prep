"""Student-view packets and sealed Calculus BC solve evidence."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from apcy import bc_blueprint_constants as K
from apcy import bc_frq, bc_items
from apcy.bc_ledger import load_ledger
from apcy.package import canonical_json
from apcy.review_policy import MODEL_LINES, actor_line, model_identity
from apcy.svg_safe import FigureProblem, check_svg, read_figure
from apcy.yamlio import load_yaml, load_yaml_text


class SolveError(ValueError):
    """Invalid packet, seal or score evidence."""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def yaml_bytes(data: Any) -> bytes:
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True).encode()


def atomic_write(path: Path, data: bytes) -> None:
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def locked(directory: Path):
    """Serialize updates to a form without leaving a lock file in the repository."""
    import fcntl

    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def label(row: dict) -> str:
    return f"{row['item']}/{row['part']}" if "part" in row else row["item"]


class SolveForm:
    def __init__(self, repo: Path, form: dict, items: dict):
        self.repo = repo.resolve()
        self.name = form["form"]
        self.base = repo / bc_items.ITEMS_DIR / self.name
        self.review = repo / "reviews" / "calculus-bc" / self.name
        self.items = items
        self.plans = {plan["id"]: plan for plan in [*form["slots"], *form["frq"]]}
        if self.plans.keys() != items.keys():
            raise SolveError(f"{self.name}: packet and seals require every planned item")
        self.hashes = bc_items.hashes(items, self.base)
        self.answers = []
        self.seconds = {}
        for item, plan in self.plans.items():
            for part in plan.get("parts", [None]):
                row = {"item": item}
                if part is not None:
                    row["part"] = part["part"]
                key = label(row)
                if key not in self.hashes:
                    raise SolveError(f"{key}: planned answer is missing from the item source")
                row.update(item_hash=self.hashes[key], answer=None)
                if part is None:
                    row.update(value=None, method=None)
                else:
                    row["solution"] = None
                row["seconds"] = None
                self.answers.append(row)
                self.seconds[key] = (part if part is not None else plan)["seconds"]
        if self.seconds.keys() != self.hashes.keys():
            raise SolveError(f"{self.name}: item parts differ from the blueprint")

    def ledger(self) -> tuple[dict, dict]:
        path = self.review / "checks.yaml"
        ledger, problems = load_ledger(path)
        if ledger is None or problems:
            raise SolveError("\n".join(map(str, problems)))
        rows = {label(row): row for row in ledger["rows"]}
        if ledger["form"] != self.name or len(rows) != len(ledger["rows"]):
            raise SolveError(f"{path}: wrong form or duplicate ledger rows")
        if rows.keys() != self.hashes.keys() or any(
            row["item_hash"] != self.hashes[key] for key, row in rows.items()
        ):
            raise SolveError(f"{path}: need a current ledger row for every item and part")
        legacy = ledger["protocol"] == K.PROTOCOL
        for key, row in rows.items():
            if actor_line(row["author"], legacy=legacy) is None:
                raise SolveError(f"{key}: unknown author model or family")
            plan = self.plans[row["item"]]
            if ("/" in key) != (row["response_format"] == "paper"):
                raise SolveError(f"{key}: ledger response format differs from the item")
            if "part" in row:
                part = next(p for p in plan["parts"] if p["part"] == row["part"])
                if [p["id"] for p in row.get("points", [])] != [p["id"] for p in part["points"]]:
                    raise SolveError(f"{key}: ledger points differ from the plan")
            elif row.get("key") != self.items[key]["key"] or row["key"] != plan["planned_key"]:
                raise SolveError(f"{key}: ledger key differs from the item or plan")
        return ledger, rows


def require_independent(line: str, rows: dict, role: str) -> None:
    if line not in MODEL_LINES:
        raise SolveError(f"unknown {role} line {line!r}")
    for key, row in rows.items():
        if actor_line(row["author"], legacy=True) == line:
            raise SolveError(f"{key}: {role} line {line} equals the author line")


def _blocks(blocks: list[dict], figure: str | None = None) -> list[str]:
    rendered = []
    for block in blocks:
        kind = block["type"]
        if kind == "paragraph":
            line = block["text"]
        elif kind == "math-display":
            line = f"\\[\n{block['tex']}\n\\]"
        elif kind == "math-inline":
            line = f"\\({block['tex']}\\)"
        elif kind == "table":

            def cells(values: list[str]) -> str:
                return "| " + " | ".join(v.replace("|", r"\|") for v in values) + " |"

            columns = block["columns"]
            line = "\n".join(
                [
                    cells(columns),
                    cells(["---"] * len(columns)),
                    *(cells(row) for row in block["rows"]),
                ]
            )
        elif kind == "figure" and figure is not None:
            line = figure
        else:
            raise SolveError(f"unsupported student-view block {kind!r}")
        rendered.append(line)
    return rendered


def student_view(source: SolveForm) -> dict[str, bytes]:
    """Serialize only explicitly selected student-facing fields, including nested blocks."""
    heading = f"# {source.name}"
    lines = [heading]
    files: dict[str, bytes] = {}
    for item_id, plan in source.plans.items():
        item = source.items[item_id]
        module = plan["module"]
        calculator = "available" if K.MODULES[module]["calculator"] == "graphing" else "off"
        lines += [f"## {item_id}", f"Module **{module}** · Calculator **{calculator}**"]
        figure = None
        if "figure" in item:
            asset = item["figure"]
            src = f"figures/{item_id}.svg"
            try:
                svg = read_figure(source.base, asset["svg"])
                check_svg(svg, src)
            except FigureProblem as error:
                raise SolveError(f"{item_id}: {error}") from error
            files[src] = svg
            figure = f"![{asset['alt']}]({src})\n\n{asset['long_description']}"
        lines += _blocks(item["stem"], figure)
        if bc_frq.is_frq(item):
            for part in item["parts"]:
                lines += [
                    f"### Part {part['part']} · Calculator {calculator}",
                    *_blocks(part["stem"]),
                ]
        else:
            lines += [f"**{letter}.** {item['options'][letter]}" for letter in "ABCD"]
    files["questions.md"] = ("\n\n".join(lines) + "\n").encode()
    return files


def packet(source: SolveForm, line: str, output: Path) -> Path:
    if output.is_symlink():
        raise SolveError(f"{output}: output cannot be a symlink")
    target = output.resolve()
    if target.is_relative_to(source.repo):
        raise SolveError(f"{target}: output must be outside the repository")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise SolveError(f"{target}: expected a new or empty directory")
    _, rows = source.ledger()
    require_independent(line, rows, "solver")
    files = student_view(source)
    files["answers.yaml"] = yaml_bytes(
        {"form": source.name, "solver": line, "answers": source.answers}
    )
    item_hashes = [
        {
            "item": item,
            "item_hash": (
                source.hashes[item]
                if item in source.hashes
                else digest(
                    canonical_json(
                        {
                            key: value
                            for key, value in source.hashes.items()
                            if key.startswith(f"{item}/")
                        }
                    )
                )
            ),
        }
        for item in source.plans
    ]
    manifest = {
        "form": source.name,
        "solver": line,
        "items": item_hashes,
        "files": {name: digest(data) for name, data in sorted(files.items())},
    }
    manifest["packet_sha256"] = digest(canonical_json(manifest))
    files["manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{target.name}.", dir=target.parent))
    try:
        for name, data in files.items():
            path = staging / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)
        staging.replace(target)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return target


def _short_text(value: object, limit: int) -> bool:
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit


def checked_answers(source: SolveForm, path: Path, data: bytes, line: str) -> dict[str, dict]:
    table = load_yaml_text(data.decode("utf-8"), path)
    if (
        not isinstance(table, dict)
        or set(table) != {"form", "solver", "answers"}
        or not isinstance(table["answers"], list)
    ):
        raise SolveError(f"{path}: expected the packet's form, solver and answer list")
    if table["form"] != source.name or table["solver"] != line:
        raise SolveError(f"{path}: answer table must be for {source.name} and solver line {line}")
    entries = table["answers"]
    expected = {label(row): row for row in source.answers}
    answers = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("item"), str):
            raise SolveError(f"{path}: each answer needs an item id")
        key = label(entry)
        template = expected.get(key)
        if (
            template is None
            or key in answers
            or entry["item"] != template["item"]
            or entry.get("part") != template.get("part")
        ):
            raise SolveError(f"{path}: unexpected or duplicate answer for {key}")
        if entry.get("item_hash") != template["item_hash"]:
            raise SolveError(f"{path}: {key}: stale or missing item_hash")
        if set(entry) | ({"value"} if "part" not in template else set()) != set(template):
            raise SolveError(f"{path}: {key}: use the answer fields in the packet")
        seconds = entry["seconds"]
        if type(seconds) is not int or not 1 <= seconds <= 99999:
            raise SolveError(f"{path}: {key}: seconds must be an integer from 1 to 99999")
        answer = entry["answer"]
        if "part" not in template and type(entry.get("value")) is int:
            # The strict loader reads an unquoted whole number (`value: 126`) as an integer. Keep
            # the number as text so a sealed table need not be rewritten, which would change it.
            entry["value"] = str(entry["value"])
        if "part" in template:
            if not _short_text(answer, 200) or not _short_text(entry["solution"], len(data)):
                raise SolveError(f"{path}: {key}: a short answer and full solution are required")
        elif (
            answer not in ("A", "B", "C", "D")
            or not _short_text(entry["method"], 300)
            or (entry.get("value") is not None and not _short_text(entry["value"], 100))
        ):
            raise SolveError(f"{path}: {key}: expected A–D, a method and optional text value")
        answers[key] = entry
    if missing := expected.keys() - answers.keys():
        raise SolveError(f"{path}: missing answers for {', '.join(sorted(missing))}")
    return answers


def _seals(path: Path, data: bytes, *, legacy: bool) -> dict[str, dict]:
    records = load_yaml_text(data.decode("utf-8"), path)
    if not isinstance(records, list):
        raise SolveError(f"{path}: expected a list of seals")
    seals = {}
    seen_digests = set()
    for entry in records:
        if not isinstance(entry, dict) or set(entry) != {"line", "model", "date", "sha256"}:
            raise SolveError(f"{path}: invalid seal fields")
        line, model = entry["line"], entry["model"]
        if not isinstance(line, str) or line not in MODEL_LINES or not isinstance(model, str):
            raise SolveError(f"{path}: invalid solver identity")
        if model_identity(model, legacy=legacy) != (line, MODEL_LINES[line][1]) or line in seals:
            raise SolveError(f"{path}: unknown model, mismatched line or duplicate entry: {line}")
        try:
            if date.fromisoformat(entry["date"]).isoformat() != entry["date"]:
                raise ValueError
            if not isinstance(entry["sha256"], str) or len(entry["sha256"]) != 64:
                raise ValueError
            if bytes.fromhex(entry["sha256"]).hex() != entry["sha256"]:
                raise ValueError
        except (ValueError, TypeError) as error:
            raise SolveError(f"{path}: {line}: invalid seal date or digest") from error
        if entry["sha256"] in seen_digests:
            raise SolveError(f"{path}: duplicate answer table digest across solver lines")
        seen_digests.add(entry["sha256"])
        seals[line] = entry
    return seals


def seal(source: SolveForm, answers: Path, line: str, model: str) -> Path:
    with locked(source.review):
        ledger, rows = source.ledger()
        legacy = ledger["protocol"] == K.PROTOCOL
        identity = model_identity(model, legacy=legacy)
        if identity is None or identity[0] != line:
            raise SolveError(f"{model}: expected a registered model for {line}")
        require_independent(line, rows, "solver")
        data = answers.read_bytes()
        sha256 = digest(data)
        record_path = source.review / "seals.yaml"
        seals = (
            _seals(record_path, record_path.read_bytes(), legacy=legacy)
            if record_path.exists()
            else {}
        )
        if any(record["sha256"] == sha256 for other, record in seals.items() if other != line):
            raise SolveError(f"{answers}: duplicate answer table digest across solver lines")
        checked_answers(source, answers, data, line)
        target = source.review / "solves" / f"{line}.yaml"
        if line in seals:
            if (
                seals[line]["sha256"] == sha256
                and seals[line]["model"] == model
                and target.read_bytes() == data
            ):
                return target
            raise SolveError(f"{target}: this solver line already has a seal")
        # A retry can finish publication if interrupted between the two atomic writes.
        if target.exists() and target.read_bytes() != data:
            raise SolveError(f"{target}: refusing to replace an answer table")
        target.parent.mkdir(exist_ok=True)
        seals[line] = {
            "line": line,
            "model": model,
            "date": date.today().isoformat(),
            "sha256": sha256,
        }
        atomic_write(target, data)
        atomic_write(record_path, yaml_bytes([seals[key] for key in sorted(seals)]))
    return target


def _committed(source: SolveForm, head: str, path: Path, data: bytes) -> None:
    relative = path.resolve().relative_to(source.repo).as_posix()
    result = subprocess.run(
        ["git", "show", f"{head}:{relative}"],
        cwd=source.repo,
        capture_output=True,
        check=False,
    )
    if result.returncode or result.stdout != data:
        raise SolveError(
            f"{relative}: commit the seal and answer table before scoring or importing"
        )


def _verified_tables(source: SolveForm, rows: dict, *, legacy: bool) -> list[tuple[dict, dict]]:
    record_path = source.review / "seals.yaml"
    if not record_path.is_file():
        raise SolveError(f"{record_path}: no recorded seals")
    seal_bytes = record_path.read_bytes()
    seals = _seals(record_path, seal_bytes, legacy=legacy)
    folder = source.review / "solves"
    if not seals or {p.stem for p in folder.glob("*.yaml")} != seals.keys():
        raise SolveError(f"{folder}: need exactly one table for every recorded seal")
    head = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD"],
        cwd=source.repo,
        capture_output=True,
        text=True,
        check=False,
    )
    if head.returncode:
        raise SolveError("commit the seal and answer table before scoring or importing")
    revision = head.stdout.strip()
    tables = []
    for line, record in sorted(seals.items()):
        require_independent(line, rows, "solver")
        path = folder / f"{line}.yaml"
        data = path.read_bytes()
        if digest(data) != record["sha256"]:
            raise SolveError(f"{path}: seal does not verify")
        answers = checked_answers(source, path, data, line)
        _committed(source, revision, path, data)
        tables.append((record, answers))
    _committed(source, revision, record_path, seal_bytes)
    return tables


def _score_entries(rows: dict, tables: list[tuple[dict, dict]]) -> dict:
    return {
        (record["line"], key): {
            "solver": record["line"],
            "item": row["item"],
            "part": row["part"],
            "sealed_sha256": record["sha256"],
            "item_hash": row["item_hash"],
            "agrees": None,
            "points": dict.fromkeys(point["id"] for point in row["points"]),
        }
        for record, _ in tables
        for key, row in rows.items()
        if "part" in row
    }


def score_template(source: SolveForm, model: str) -> bytes:
    with locked(source.review):
        ledger, rows = source.ledger()
        legacy = ledger["protocol"] == K.PROTOCOL
        identity = model_identity(model, legacy=legacy)
        if identity is None:
            raise SolveError(f"unknown scorer model {model!r}")
        line, _ = identity
        if legacy:
            require_independent(line, {k: r for k, r in rows.items() if "part" in r}, "scorer")
        tables = _verified_tables(source, rows, legacy=legacy)
        entries = [
            entry
            for (solver, key), entry in _score_entries(rows, tables).items()
            if legacy or (line != solver and line != actor_line(rows[key]["author"]))
        ]
        if not legacy and not entries:
            raise SolveError(f"{line}: no free-response solve this line can score")
        return yaml_bytes({"model": model, "scores": entries})


def _scores(
    source: SolveForm, rows: dict, tables: list[tuple[dict, dict]], *, legacy: bool
) -> dict:
    expected = _score_entries(rows, tables)
    scores = {}
    for path in sorted((source.review / "scores").glob("*.yaml")):
        table = load_yaml(path)
        if (
            not isinstance(table, dict)
            or set(table) != {"model", "scores"}
            or not isinstance(table["model"], str)
            or not isinstance(table["scores"], list)
        ):
            raise SolveError(f"{path}: expected model and scores")
        identity = model_identity(table["model"], legacy=legacy)
        if identity is None or identity[0] != path.stem:
            raise SolveError(f"{path}: scorer model does not match its line")
        for entry in table["scores"]:
            if not isinstance(entry, dict) or not all(
                isinstance(entry.get(field), str) for field in ("solver", "item", "part")
            ):
                raise SolveError(f"{path}: a score needs a solver line, item id and part")
            key = label(entry)
            pair = (entry["solver"], key)
            template = expected.get(pair)
            if template is None or pair in scores or set(entry) != set(template):
                raise SolveError(f"{path}: unexpected or duplicate score for {pair}")
            require_independent(path.stem, {key: rows[key]}, "scorer")
            if not legacy and path.stem == entry["solver"]:
                raise SolveError(f"{path}: {pair}: scorer line equals the solver line")
            for field in ("item", "part", "sealed_sha256", "item_hash"):
                if entry[field] != template[field]:
                    raise SolveError(f"{path}: {pair}: stale or invalid {field}")
            points = entry["points"]
            if (
                type(entry["agrees"]) is not bool
                or not isinstance(points, dict)
                or points.keys() != template["points"].keys()
                or any(type(value) is not bool for value in points.values())
            ):
                raise SolveError(f"{path}: {pair}: record true or false for agrees and each point")
            scores[pair] = (entry, {"model": table["model"], "family": identity[1]})
    if missing := expected.keys() - scores.keys():
        line, key = min(missing)
        raise SolveError(f"{line} {key}: missing scorer evidence ({len(missing)} part solve(s))")
    return scores


def _time_evidence(source: SolveForm, ledger: dict, item: str, key: str, solve: dict) -> str | None:
    limit = K.SOLVE_TIME_FACTOR * source.seconds[key]
    if solve["seconds"] <= limit:
        return None
    line = actor_line(solve["solver"], legacy=ledger["protocol"] == K.PROTOCOL)
    summary = f"{key}: {line} took {solve['seconds']} s, over the {limit:g} s limit."
    findings = ledger["findings"]
    if not any(
        f["item"] == item and f["kind"] == "time" and f["summary"] == summary for f in findings
    ):
        ids = {f["id"] for f in findings}
        prefix = f"{source.name}-F"
        number = next((n for n in range(1, 1000) if f"{prefix}{n:03}" not in ids), None)
        if number is None:
            raise SolveError("no remaining ledger finding ids")
        findings.append(
            {
                "id": f"{prefix}{number:03}",
                "item": item,
                "kind": "time",
                "status": "open",
                "summary": summary,
            }
        )
    return summary


def import_solves(source: SolveForm) -> list[str]:
    with locked(source.review):
        ledger, rows = source.ledger()
        legacy = ledger["protocol"] == K.PROTOCOL
        tables = _verified_tables(source, rows, legacy=legacy)
        scores = _scores(source, rows, tables, legacy=legacy)
        records = {record["line"]: record["sha256"] for record, _ in tables}
        before = yaml_bytes(ledger)
        messages = []
        for key, row in rows.items():
            for old in row["solves"]:
                line = actor_line(old["solver"], legacy=legacy)
                if line not in records or records[line] != old["sealed_sha256"]:
                    raise SolveError(f"{key}: existing solve has no matching current table")
            row["solves"] = []
            points = {point["id"]: point for point in row.get("points", [])}
            for point in points.values():
                point["solvers"] = []
            for record, answers in tables:
                line = record["line"]
                answer = answers[key]
                solve = {
                    "solver": {"model": record["model"], "family": MODEL_LINES[line][1]},
                    "blind": True,
                    "sealed_sha256": record["sha256"],
                    "item_hash": answer["item_hash"],
                    "answer": answer["answer"],
                    "value": answer.get("value"),
                    "method": answer.get("method", "Written solution in sealed answer table"),
                    "seconds": answer["seconds"],
                    "agrees": answer["answer"] == row.get("key"),
                }
                if "part" in row:
                    entry, solve["scorer"] = scores[line, key]
                    solve["agrees"] = entry["agrees"]
                    for point_id, earned in entry["points"].items():
                        point = points[point_id]
                        point["solvers"].append(earned)
                        if earned != point["reference"]:
                            messages.append(
                                f"{key} {line}: point {point_id} differs from reference"
                            )
                if not solve["agrees"]:
                    messages.append(f"{key} {line}: disagreement")
                if message := _time_evidence(source, ledger, row["item"], key, solve):
                    messages.append(message)
                row["solves"].append(solve)
        result = yaml_bytes(ledger)
        if result != before:
            atomic_write(source.review / "checks.yaml", result)
        return messages
