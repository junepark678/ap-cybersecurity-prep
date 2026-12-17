"""Compile canonical exam records into deterministic derived artifacts."""

from __future__ import annotations

import argparse
import csv
import io
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from apcy import package as pkg
from apcy.validate import Report, _check_records, _load_records
from apcy.yamlio import load_json


def _records(
    root: Path,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    report = Report()
    records = _load_records(root, report)
    _check_records(records, report)
    if report.errors:
        raise ValueError("\n".join(report.errors))
    assert records.manifest is not None and records.frq is not None
    return (
        records.manifest,
        sorted(records.items.values(), key=lambda item: item["number"]),
        {record["id"]: record for record in records.stimuli.values()},
        records.frq,
    )


def _hash_report(
    manifest: dict[str, Any],
    items: list[dict[str, Any]],
    stimuli: dict[str, dict[str, Any]],
    frq: dict[str, Any],
) -> dict[str, Any]:
    per_item = [
        {"number": item["number"], "id": item["id"], "hash": pkg.item_hash(item, stimuli)}
        for item in items
    ]
    manifest_digest = pkg.manifest_hash(manifest)
    frq_digest = pkg.frq_hash(frq)
    return {
        "exam": manifest["exam"],
        "exam_hash": pkg.exam_hash([row["hash"] for row in per_item], frq_digest, manifest_digest),
        "manifest_hash": manifest_digest,
        "frq_hash": frq_digest,
        "items": per_item,
    }


def _csv_bytes(headers: list[str], rows: list[list[Any]]) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def _artifacts(root: Path) -> dict[str, bytes]:
    return artifacts_from_records(*_records(root))


def artifacts_from_records(
    manifest: dict[str, Any],
    items: list[dict[str, Any]],
    stimuli: dict[str, dict[str, Any]],
    frq: dict[str, Any],
) -> dict[str, bytes]:
    """Assemble from the same validated records used by downstream checks."""
    package = pkg.build_package(manifest, items, stimuli, frq)
    hashes = _hash_report(manifest, items, stimuli, frq)
    keys = _csv_bytes(
        ["exam", "exam_hash", "question", "key"],
        [[manifest["exam"], hashes["exam_hash"], item["number"], item["key"]] for item in items],
    )
    alignment = _csv_bytes(
        ["question", "key", "skill", "LO", "topic", "difficulty"],
        [
            [
                item["number"],
                item["key"],
                item["skill"],
                item["lo"],
                item["topic"],
                item["difficulty"],
            ]
            for item in items
        ],
    )
    return {
        "package.json": pkg.dumps_package(package).encode("utf-8"),
        "key.csv": keys,
        "alignment.csv": alignment,
        "hashes.json": (
            json.dumps(hashes, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        ).encode("utf-8"),
    }


def _check_question_fields(path: Path) -> None:
    package = load_json(path)
    forbidden = {
        "key",
        "explanation",
        "option_evidence",
        "misconception_tags",
        "skill",
        "lo",
        "difficulty",
        "review_note",
    }

    def visit(value: Any, where: str) -> None:
        if isinstance(value, dict):
            leaked = forbidden.intersection(value)
            if leaked:
                raise ValueError(f"{path}: {where}: question package leaks {sorted(leaked)}")
            for key, child in value.items():
                visit(child, f"{where}.{key}")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                visit(child, f"{where}[{index}]")

    visit({key: value for key, value in package.items() if key != "answers"}, "package")


def _figure_sources(value: Any) -> set[str]:
    sources: set[str] = set()
    if isinstance(value, dict):
        if value.get("type") == "figure" and isinstance(value.get("src"), str):
            sources.add(value["src"])
        for child in value.values():
            sources.update(_figure_sources(child))
    elif isinstance(value, list):
        for child in value:
            sources.update(_figure_sources(child))
    return sources


def _write(root: Path, output: Path, check: bool, require_all: bool = False) -> int:
    try:
        artifacts = _artifacts(root)
        figures = sorted(_figure_sources(json.loads(artifacts["package.json"])))
        if check:
            mismatches = [
                name
                for name, content in artifacts.items()
                if not (output / name).is_file() or (output / name).read_bytes() != content
            ]
            if not require_all:
                mismatches = [name for name in mismatches if (output / name).exists()]
            elif output.resolve() != root.resolve():
                mismatches += [
                    source
                    for source in figures
                    if not (output / source).is_file()
                    or (output / source).read_bytes() != (root / source).read_bytes()
                ]
            if mismatches:
                print(
                    "apcy compile: generated files differ: " + ", ".join(mismatches),
                    file=sys.stderr,
                )
                return 1
        else:
            output.mkdir(parents=True, exist_ok=True)
            for name, content in artifacts.items():
                (output / name).write_bytes(content)
            for source in figures:
                destination = output / source
                if destination.resolve() == (root / source).resolve():
                    continue
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(root / source, destination)
            _check_question_fields(output / "package.json")
    except (OSError, ValueError, KeyError) as error:
        print(str(error), file=sys.stderr)
        return 1
    print(f"apcy compile: ok ({output})")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy compile")
    parser.add_argument("exam_dir", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    output = args.output or (args.exam_dir if args.check else Path("build") / args.exam_dir.name)
    return _write(args.exam_dir, output, args.check, require_all=args.output is not None)


def hash_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy hash")
    parser.add_argument("exam_dir", type=Path)
    args = parser.parse_args(argv)
    try:
        manifest, items, stimuli, frq = _records(args.exam_dir)
        print(json.dumps(_hash_report(manifest, items, stimuli, frq), sort_keys=True, indent=2))
    except (OSError, ValueError, KeyError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0
