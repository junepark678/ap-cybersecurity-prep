"""Record and verify a Linux release candidate and its local run evidence."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path
from tempfile import NamedTemporaryFile

from apcy import council, release, release_candidate_files, release_desktop
from apcy import release_archive as archive
from apcy.release_final import _candidates, _file
from apcy.yamlio import LoadError, load_json, load_json_text, load_yaml_text

RECORD = "release/CANDIDATE.md"
LEDGER = "reviews/batch/ledger.yaml"
RUNS = {
    "content": "content (verified-content)",
    "guard": "guard (verified-guard)",
    "app": "app",
    "app-e2e": "app-e2e",
    "pdf": "pdf (all)",
    "release": "release",
    "desktop-smoke": "desktop-smoke",
    "desktop-bundle": "desktop-bundle",
}
TOOLS = ("Python", "uv", "Node", "pnpm", "Rust", "Playwright", "TeX image", "Alpine image")
DETAILS = (
    "Commit",
    "Private artifacts",
    "Batch ledger",
    "Batch ledger SHA-256",
    "Batch ledger stage",
    "Bundle",
    "Bundle bytes",
    "Bundle SHA-256",
    "Sibling file list SHA-256",
    "AppImage",
    "Platform",
    "Architecture",
    "AppImage SHA-256",
    "Licence notices SHA-256",
    "Dependency inventory SHA-256",
    "Verification report SHA-256",
)
RUN_FIELDS = ("command", "images", "counts", "log_sha256")
HEADERS = (
    ("Candidate", ("Field", "Value")),
    ("Exam hashes", ("Exam", "SHA-256")),
    ("Local runs", ("Run", "Command", "Container image digests", "Result counts", "Log SHA-256")),
    ("Tool versions", ("Tool", "Version or digest")),
)
COMMIT = re.compile(r"[0-9a-f]{40}")
IMAGE = re.compile(r"sha256:[0-9a-f]{64}")
TITLE = "# Release candidate"


def _object(value, fields, name: str) -> dict:
    if not isinstance(value, dict) or value.keys() != set(fields):
        raise ValueError(f"{name}: expected exactly these fields: {', '.join(fields)}")
    return value


def _text(value) -> bool:
    return isinstance(value, str) and bool(value) and value == value.strip() and value.isprintable()


def _images(value) -> bool:
    return isinstance(value, dict) and all(
        _text(name) and isinstance(digest, str) and IMAGE.fullmatch(digest)
        for name, digest in value.items()
    )


def _counts(value) -> bool:
    return (
        isinstance(value, dict)
        and bool(value)
        and all(_text(name) and type(count) is int and count >= 0 for name, count in value.items())
    )


def _run(value: dict, name: str) -> None:
    if not (
        _text(value["command"])
        and _images(value["images"])
        and _counts(value["counts"])
        and council._is_hash(value["log_sha256"])
    ):
        raise ValueError(f"{name}: invalid command, image digests, result counts or log SHA-256")


def _tools(value) -> dict:
    tools = _object(value, TOOLS, "tools")
    if not (
        all(_text(version) for version in tools.values())
        and all(IMAGE.fullmatch(tools[key]) for key in ("TeX image", "Alpine image"))
    ):
        raise ValueError("tools: expected printable versions and sha256: image digests")
    return tools


def _evidence(path: Path, commit: str) -> tuple[Path, dict, dict]:
    archive._regular(path)
    raw = _object(
        load_json(path), ("commit", "artifact_dir", "pdf_target", "tools", "runs"), "evidence"
    )
    if raw["commit"] != commit or raw["pdf_target"] != "all":
        raise ValueError("evidence: expected the HEAD commit and pdf_target 'all'")
    location = raw["artifact_dir"]
    if not _text(location) or not Path(location).is_absolute():
        raise ValueError("evidence: expected an absolute artifact_dir")
    folder = Path(location).resolve(strict=True)
    archive._directory(folder)
    tools = _tools(raw["tools"])
    runs = {}
    for name, value in _object(raw["runs"], RUNS, "evidence runs").items():
        value = _object(value, ("command", "images", "counts", "log", "exit_code"), name)
        if type(value["exit_code"]) is not int or value["exit_code"] != 0:
            raise ValueError(f"{name}: expected a successful exit code")
        if not _text(value["log"]):
            raise ValueError(f"{name}: expected a relative log path under artifact_dir")
        archive._safe_name(value["log"])
        log = _file(folder, value["log"])
        run = {key: value[key] for key in ("command", "images", "counts")}
        run["log_sha256"] = archive._digest(log)
        _run(run, name)
        runs[name] = run
    return folder, tools, runs


def _cell(value: str) -> str:
    # Keep shell punctuation literal in both the rendered and plain-text tables.
    return re.sub(r"[&<>|\\`*_\[\]~]", lambda match: f"&#{ord(match[0])};", value)


def _table(header: tuple, rows) -> str:
    def line(values) -> str:
        return "| " + " | ".join(map(_cell, values)) + " |"

    return "\n".join([line(header), line(["---"] * len(header)), *(line(row) for row in rows)])


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _render(details: dict, hashes: dict, runs: dict, tools: dict) -> str:
    rows = (
        ((key, details[key]) for key in DETAILS),
        ((exam, hashes[exam]) for exam in release.FORMS),
        (
            (label, run["command"], _json(run["images"]), _json(run["counts"]), run["log_sha256"])
            for name, label in RUNS.items()
            for run in (runs[name],)
        ),
        ((key, tools[key]) for key in TOOLS),
    )
    return (
        TITLE
        + "\n"
        + "".join(
            f"\n## {heading}\n\n{_table(columns, body)}\n"
            for (heading, columns), body in zip(HEADERS, rows, strict=True)
        )
    )


def _read_table(section: str, heading: str, columns: tuple) -> dict:
    lines = section.splitlines()
    if lines[:4] != [heading, "", *_table(columns, []).splitlines()]:
        raise ValueError(f"malformed candidate section: {heading}")
    values = {}
    for line in lines[4:]:
        if not line:
            continue
        row = [
            html.unescape(value)
            for value in line.removeprefix("| ").removesuffix(" |").split(" | ")
        ]
        if len(row) != len(columns) or row[0] in values:
            raise ValueError(f"malformed or repeated row in {heading}")
        values[row[0]] = row[1] if len(columns) == 2 else row[1:]
    return values


def _read_record(text: str) -> tuple[dict, dict]:
    title, *sections = text.split("\n## ")
    if title != TITLE + "\n" or len(sections) != len(HEADERS):
        raise ValueError("malformed candidate headings")
    details, hashes, rows, tools = (
        _read_table(section, heading, columns)
        for section, (heading, columns) in zip(sections, HEADERS, strict=True)
    )
    _object(details, DETAILS, "candidate")
    _object(hashes, release.FORMS, "exam hashes")
    _object(rows, RUNS.values(), "local runs")
    _tools(tools)
    for field in DETAILS:
        if field.endswith("SHA-256") and not council._is_hash(details[field]):
            raise ValueError(f"invalid {field}")
    if not (
        COMMIT.fullmatch(details["Commit"])
        and _text(details["Private artifacts"])
        and Path(details["Private artifacts"]).is_absolute()
        and details["Batch ledger"] == LEDGER
        and details["Batch ledger stage"] in council.STAGES
        and re.fullmatch(r"[1-9][0-9]*", details["Bundle bytes"])
        and details["Bundle"].endswith(".zip")
        and "/" not in details["Bundle"]
        and details["AppImage"] == release_desktop._PACKAGE
        and details["Platform"] == "Linux"
        and details["Architecture"] == "x86_64"
        and all(map(council._is_hash, hashes.values()))
        and len(set(hashes.values())) == len(hashes)
    ):
        raise ValueError("invalid candidate commit, location, ledger, artifact or exam hashes")
    archive._safe_name(details["Bundle"])
    runs = {}
    for name, label in RUNS.items():
        run = dict(zip(RUN_FIELDS, rows[label], strict=True))
        for key in ("images", "counts"):
            run[key] = load_json_text(run[key], f"{label} {key}")
        _run(run, label)
        runs[name] = run
    if text != _render(details, hashes, runs, tools):
        raise ValueError("malformed candidate Markdown")
    return details, hashes


def _git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root)


def _product_paths(paths: bytes) -> list[bytes]:
    return [
        name
        for name in paths.split(b"\0")
        if name and name != RECORD.encode() and not name.startswith(b"reviews/")
    ]


def _same_product(root: Path, head: str, commit: str) -> None:
    result = subprocess.run(
        ["git", "--no-replace-objects", "merge-base", "--is-ancestor", commit, head],
        cwd=root,
        capture_output=True,
    )
    if result.returncode != 0:
        raise ValueError("candidate commit is not HEAD or an ancestor of HEAD")
    diff = ("diff", "--name-only", "--no-renames", "--ignore-submodules=none", "-z")
    if _product_paths(_git(root, *diff, commit, head, "--")):
        raise ValueError("product paths differ between the candidate commit and HEAD")
    if _product_paths(_git(root, *diff, head, "--")):
        raise ValueError("product paths differ between HEAD and the checkout")
    # Canonical compilation reads from the working directory, including any extra records.
    if _git(root, "ls-files", "--others", "-z", "--", *(f"exams/{exam}" for exam in release.FORMS)):
        raise ValueError("untracked paths in the canonical exam directories")


def _exam_hashes(root: Path) -> dict[str, str]:
    return {
        exam: council._source_hashes(release.canonical_source(root, exam))["exam_hash"]
        for exam in release.FORMS
    }


def _ledger_bytes(root: Path, commit: str) -> bytes:
    return _git(root, "show", f"{commit}:{LEDGER}")


def _desktop(directory: Path, commit: str, hashes: dict) -> tuple[Path, dict]:
    files = archive._desktop(directory, commit)
    image = next(path for path in files.values() if path.name == release_desktop._PACKAGE)
    summary = load_json(image.with_name("verification.json"))
    if {row["id"]: row["hash"] for row in summary["catalogue"]["exams"]} != hashes:
        raise ValueError("desktop catalogue differs from candidate exam hashes")
    return image, files


def _bundle(root: Path, bundle: Path, commit: str, hashes: dict, desktop: dict) -> str:
    if bundle.suffix != ".zip":
        raise ValueError("expected a .zip file with a sibling release folder")
    folder = bundle.with_suffix("")
    names = archive._contents(folder)
    release_candidate_files.check_bundle_files(folder, names)
    expected = {*archive._documents(root, Path(), final=True), *desktop, archive.COMBINED}
    if names != expected | {archive.MANIFEST}:
        raise ValueError("unexpected or missing files in the final release inventory")
    archive._check_zip(bundle, folder, names)
    manifest = folder / archive.MANIFEST
    release_build = archive.Release(root, commit, True, hashes, {}, None)
    if manifest.read_bytes() != release_build.manifest(folder, expected):
        raise ValueError("release MANIFEST.json differs from candidate commit, hashes or files")
    for name, path in desktop.items():
        if archive._digest(folder / name) != archive._digest(path):
            raise ValueError(f"desktop intake differs from release bundle: {name}")
    return archive._digest(manifest)


def _create(root: Path, head: str, args: argparse.Namespace) -> str:
    if args.bundle is None or args.desktop is None or args.evidence is None or args.appimage:
        raise ValueError("writing a candidate requires --bundle, --desktop and --evidence")
    _same_product(root, head, head)
    hashes = _exam_hashes(root)
    if hashes != _candidates(root, args.candidates):
        raise ValueError("compiled exam hashes differ from tracker candidates")
    ledger = _file(root, LEDGER)
    ledger_bytes = _ledger_bytes(root, head)
    if ledger.read_bytes() != ledger_bytes:
        raise ValueError("batch ledger differs from HEAD")
    rounds = council.read_ledger(ledger, exam=None, root=root)
    if not rounds or {row["exam"]: row["exam_hash"] for row in rounds[-1]["exams"]} != hashes:
        raise ValueError("compiled exam hashes differ from the latest batch ledger round")
    folder, tools, runs = _evidence(args.evidence, head)
    bundle = args.bundle.absolute()
    image, desktop = _desktop(args.desktop.absolute(), head, hashes)
    if any(not path.resolve().is_relative_to(folder) for path in (bundle, image)):
        raise ValueError("keep both release artifacts under the evidence artifact_dir")
    listing = _bundle(root, bundle, head, hashes, desktop)
    release_candidate_files.check_appimage_files(image)
    details = {
        "Commit": head,
        "Private artifacts": str(folder),
        "Batch ledger": LEDGER,
        "Batch ledger SHA-256": hashlib.sha256(ledger_bytes).hexdigest(),
        "Batch ledger stage": rounds[-1]["stage"],
        "Bundle": bundle.name,
        "Bundle bytes": str(bundle.stat().st_size),
        "Bundle SHA-256": archive._digest(bundle),
        "Sibling file list SHA-256": listing,
        "AppImage": image.name,
        "Platform": "Linux",
        "Architecture": "x86_64",
        "AppImage SHA-256": archive._digest(image),
        "Licence notices SHA-256": archive._digest(image.with_name(release_desktop._NOTICES)),
        "Dependency inventory SHA-256": archive._digest(image.with_name("appimage-inventory.json")),
        "Verification report SHA-256": archive._digest(
            image.with_name("appimage-verification.json")
        ),
    }
    text = _render(details, hashes, runs, tools)
    _read_record(text)
    return text


def _check(root: Path, head: str, args: argparse.Namespace) -> None:
    if args.desktop is not None or args.candidates is not None or args.evidence is not None:
        raise ValueError("--check accepts optional --bundle and --appimage paths")
    details, hashes = _read_record(_file(root, RECORD).read_bytes().decode("utf-8"))
    _same_product(root, head, details["Commit"])
    if _exam_hashes(root) != hashes:
        raise ValueError("recorded exam hashes differ from the checkout")
    data = _ledger_bytes(root, details["Commit"])
    if hashlib.sha256(data).hexdigest() != details["Batch ledger SHA-256"]:
        raise ValueError("recorded batch ledger SHA-256 differs from the candidate commit")
    rounds = load_yaml_text(data.decode("utf-8"), LEDGER)["rounds"]
    if (
        not rounds
        or rounds[-1]["stage"] != details["Batch ledger stage"]
        or {row["exam"]: row["exam_hash"] for row in rounds[-1]["exams"]} != hashes
    ):
        raise ValueError(
            "recorded ledger stage or exam hashes differ from the latest candidate round"
        )
    for path, field in ((args.bundle, "Bundle"), (args.appimage, "AppImage")):
        if path is not None:
            archive._regular(path)
            if archive._digest(path) != details[f"{field} SHA-256"]:
                raise ValueError(f"{field} SHA-256 differs from the candidate record")
    if args.bundle is not None and str(args.bundle.stat().st_size) != details["Bundle bytes"]:
        raise ValueError("bundle size differs from the candidate record")


def _write(root: Path, text: str) -> None:
    path = root / RECORD
    path.parent.mkdir(exist_ok=True)
    archive._directory(path.parent)
    if path.exists() or path.is_symlink():
        archive._regular(path)
    with NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as stream:
        staged = Path(stream.name)
        try:
            stream.write(text)
            stream.close()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def main(args: argparse.Namespace) -> int:
    root = Path.cwd()
    try:
        head = archive._commit(root)
        if args.check:
            _check(root, head, args)
            print(f"Verified {RECORD}")
        else:
            _write(root, _create(root, head, args))
            print(f"Wrote {RECORD}")
    except (
        OSError,
        ValueError,
        LoadError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
        zlib.error,
        RuntimeError,
    ) as error:
        print(f"release candidate: {error}", file=sys.stderr)
        return 1
    return 0
