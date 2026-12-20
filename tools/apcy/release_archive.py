"""Developer commands for assembling and verifying the printable release."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import stat
import subprocess
import sys
import zipfile
import zlib
from contextlib import redirect_stdout
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory

from apcy import assemble, guard, pdf
from apcy.pdf.checks import check_info, check_text
from apcy.release import FORMS
from apcy.yamlio import LoadError, load_json

MANIFEST = "MANIFEST.json"
COMBINED = "all-keys.pdf"
FIXTURE = "fx-full"


def configure(parser: argparse.ArgumentParser) -> None:
    commands = parser.add_subparsers(dest="action", required=True)
    build = commands.add_parser("build", help="assemble and verify a release")
    build.add_argument("--output", type=Path, default=Path("build/release"), help="output folder")
    build.add_argument(
        "--desktop", type=Path, help="verified installer tree (required for --final)"
    )
    check = commands.add_parser("check", help="inspect the ZIP and its sibling folder read-only")
    check.add_argument("archive", type=Path, metavar="ZIP")
    for command in (build, check):
        command.add_argument(
            "--proofs", type=Path, help="proof root (default build for builds and --final)"
        )
        command.add_argument("--final", action="store_true", help="require five approved exams")
    candidate = commands.add_parser("candidate", help="record or verify a release candidate")
    candidate.add_argument("--check", action="store_true", help="verify release/CANDIDATE.md")
    candidate.add_argument("--bundle", type=Path, help="final release ZIP with a sibling folder")
    candidate.add_argument("--desktop", type=Path, help="desktop-linux.sh evidence intake")
    candidate.add_argument("--candidates", help="tracker JSON (defaults to APCY_SWEEP_CANDIDATES)")
    candidate.add_argument("--evidence", type=Path, help="JSON manifest of successful local runs")
    candidate.add_argument("--appimage", type=Path, help="AppImage to verify with --check")


def _commit(root: Path) -> str:
    head = subprocess.check_output(["git", "rev-parse", "--verify", "HEAD"], cwd=root, text=True)
    if not re.fullmatch("[0-9a-f]{40}", head.strip()):
        raise ValueError("expected the full Git commit")
    return head.strip()


def _hashes(root: Path, proofs: Path, final: bool) -> dict[str, str]:
    if final:
        from apcy.release_final import verify_final

        hashes = verify_final(root, proofs)
        if (
            set(hashes) != set(FORMS)
            or not all(re.fullmatch("[0-9a-f]{64}", value) for value in hashes.values())
            or len(set(hashes.values())) != len(FORMS)
        ):
            raise ValueError("expected five approved exam hashes")
        return hashes
    records = assemble._records(root / "exams/fixtures" / FIXTURE)
    return dict.fromkeys(FORMS, assemble._hash_report(*records)["exam_hash"])


def _safe_name(name: str) -> None:
    parts = name.casefold().split("/")
    if (
        not name.isprintable()
        or "\\" in name
        or ":" in name
        or any(
            part in {"", ".", ".."}
            or part.endswith((".", " "))
            or PureWindowsPath(part).is_reserved()
            for part in parts
        )
    ):
        raise ValueError(f"unsafe release path: {name!r}")
    if (
        guard.APP_MARKS.search(name)
        or any(part.split(".")[0] in guard.FORBIDDEN_SEGMENTS for part in parts)
        or parts[-1] in guard.EXTRACTED_TEXT_NAMES
        or re.search(r"(?:extracted|reference|source)[-_ ]text|ced[-_ ]extracted", parts[-1])
    ):
        raise ValueError(f"forbidden release name: {name!r}")


def _regular(path: Path) -> None:
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"expected a regular file: {path}")


def _directory(path: Path) -> None:
    if path.is_symlink() or path.is_junction() or not path.is_dir():
        raise ValueError(f"expected a real directory: {path}")


def _contents(folder: Path) -> set[str]:
    """Visit the whole tree, including hidden entries. Never follow a link."""
    files = set()

    def visit(directory: Path) -> None:
        _directory(directory)
        children = list(directory.iterdir())
        if not children:
            raise ValueError(f"empty release directory: {directory}")
        for path in children:
            name = path.relative_to(folder).as_posix()
            _safe_name(name)
            if path.is_dir():
                visit(path)
            else:
                _regular(path)
                files.add(name)

    visit(folder)
    return files


def _desktop(directory: Path, commit: str) -> dict[str, Path]:
    from apcy.release_desktop import desktop_files

    _directory(directory)
    files = {}
    for path in desktop_files(directory, commit):
        name = "desktop/" + path.relative_to(directory).as_posix()
        _safe_name(name)
        _regular(path)
        files[name] = path
    if not files:
        raise ValueError("empty desktop inventory")
    return files


def _documents(root: Path, proofs: Path, final: bool) -> dict[str, Path]:
    files = {}
    for exam in FORMS:
        directory = proofs / (exam if final else FIXTURE) / "pdf"
        for stem in pdf.DOCUMENTS:
            files[f"{exam}/{stem}.pdf"] = directory / f"{stem}.pdf"
    for stem in pdf.study.inventory(root / "study"):
        files[f"study/{stem}.pdf"] = proofs / "study/pdf" / f"{stem}.pdf"
    return files


def _qualify(root: Path, proofs: Path, final: bool) -> dict:
    # verify_final checks the five production exams against their approved inventories.
    if not final:
        directory = proofs / FIXTURE / "pdf"
        _directory(directory.parent)
        _directory(directory)
        for stem in pdf.DOCUMENTS:
            _regular(directory / f"{stem}.pdf")
        with redirect_stdout(io.StringIO()):
            if pdf.render(root / "exams/fixtures" / FIXTURE, directory, "a4", check=True):
                raise ValueError(f"unqualified proofs: {directory}")

    # TeX and the link checker run in the print container. Bind its completion marker
    # to the current sources here and to the actual shipped page text in check_pdfs.
    directory = proofs / "study/pdf"
    _directory(directory.parent)
    _directory(directory)
    _regular(directory / "sources.json")
    _regular(directory / "pages.json")
    source = root / "study"
    inputs = pdf.study.inventory(source)
    books = pdf.study.documents(source, inputs)
    paths = {path for group in inputs.values() for path in group}
    paths.update(Path(figure) for book in books.values() for figure in book.figures)
    if load_json(directory / "sources.json") != {
        str(path): _digest(source / path) for path in paths
    }:
        raise ValueError("study source hashes differ from qualified proofs")
    evidence = load_json(directory / "pages.json")
    if not isinstance(evidence, dict):
        raise ValueError("invalid study page inventory")
    return {key: value for key, value in evidence.items() if key != "reference_outputs"}


def _pages(path: Path) -> list[str]:
    info = subprocess.check_output(["pdfinfo", path], encoding="utf-8")
    text = subprocess.check_output(
        ["pdftotext", "-layout", "-eol", "unix", path, "-"], encoding="utf-8"
    )
    pages = text.removesuffix("\f").split("\f")
    try:
        check_info(info, "a4")
        if re.search(r"^(?:Title|Subject|Keywords):[ \t]*\S|^Custom Metadata: +yes", info, re.M):
            raise ValueError("non-neutral PDF metadata")
        if not re.search(rf"^Pages:\s+{len(pages)}$", info, re.MULTILINE):
            raise ValueError("text layer page count differs from pdfinfo")
        for number, page in enumerate(pages, 1):
            check_text(page)
            if not page.strip():
                raise ValueError(f"page {number} has no text")
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error
    return pages


def _digest(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def _write_zip(archive: Path, folder: Path, names: set[str]) -> None:
    # ZipInfo defaults to the ZIP epoch. Store the already compressed PDFs and installers.
    with zipfile.ZipFile(archive, "x", allowZip64=False) as bundle:
        for name in sorted(names):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            mode = 0o755 if name.endswith(".AppImage") else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            with (folder / name).open("rb") as source, bundle.open(info, "w") as member:
                shutil.copyfileobj(source, member)


def _zip_member_name(info: zipfile.ZipInfo) -> str:
    name = info.orig_filename
    _safe_name(name)
    # Reject links, directories, encrypted members and alternate paths in extra fields.
    kind = stat.S_IFMT(info.external_attr >> 16)
    if kind not in (0, stat.S_IFREG) or info.external_attr & 16 or info.flag_bits & 1 or info.extra:
        raise ValueError(f"unsafe ZIP member metadata: {name}")
    return name


def _check_zip(archive: Path, folder: Path, names: set[str]) -> None:
    _regular(archive)
    with zipfile.ZipFile(archive) as bundle:
        seen = set()
        for info in bundle.infolist():
            name = _zip_member_name(info)
            if name in seen or name not in names:
                raise ValueError(f"duplicate or unexpected ZIP member: {name}")
            seen.add(name)
            path = folder / name
            if path.stat().st_size != info.file_size:
                raise ValueError(f"ZIP size differs from folder: {name}")
            with bundle.open(info) as member, path.open("rb") as source:
                while chunk := member.read(1024 * 1024):
                    if chunk != source.read(len(chunk)):
                        raise ValueError(f"ZIP bytes differ from folder: {name}")
                if source.read(1):
                    raise ValueError(f"truncated ZIP member: {name}")
        if seen != names:
            raise ValueError(f"missing ZIP members: {sorted(names - seen)}")


def _publish(staged: Path, archive: Path, names: set[str]) -> None:
    """Replace only a matching prior pair. Keep the previous folder until both renames succeed."""
    output = archive.with_suffix("")
    folder = staged.with_suffix("")
    previous = staged.parent / "previous"
    if output.is_symlink() or output.is_junction() or archive.is_symlink():
        raise ValueError("refusing to replace a link")
    if output.exists() and any(output.iterdir()):
        # A prior rehearsal may have omitted the installers, or used another commit.
        existing = _contents(output)
        if any(not name.startswith("desktop/") for name in existing ^ names):
            raise ValueError(f"refusing to replace unrelated files in {output}")
        _check_zip(archive, output, existing)
        output.rename(previous)
    elif archive.exists():
        raise ValueError(f"refusing to replace an unpaired ZIP: {archive}")
    try:
        folder.replace(output)
        staged.replace(archive)
    except OSError:
        if not folder.exists():
            output.rename(folder)
        if previous.exists():
            previous.rename(output)
        raise


@dataclass(frozen=True)
class Release:
    root: Path
    commit: str
    final: bool
    hashes: dict[str, str]
    documents: dict[str, Path]
    study_evidence: dict | None

    def manifest(self, folder: Path, names: set[str]) -> bytes:
        files = [
            {"name": name, "size": (folder / name).stat().st_size, "sha256": _digest(folder / name)}
            for name in sorted(names)
        ]
        record = {
            "commit": self.commit,
            "final": self.final,
            "exam_hashes": self.hashes,
            "files": files,
        }
        return (json.dumps(record, sort_keys=True, indent=2) + "\n").encode()

    def check_pdfs(self, folder: Path) -> None:
        keys = []
        study_pages = []
        for name, proof in self.documents.items():
            path = folder / name
            if self.study_evidence is not None:
                _regular(proof)
                if _digest(path) != _digest(proof):
                    raise ValueError(f"release differs from qualified proof: {name}")
            elif name.startswith("exam-") and _digest(path) != _digest(
                folder / FORMS[0] / path.name
            ):
                raise ValueError(f"rehearsal slots differ: {name}")
            pages = _pages(path)
            if name.startswith("study/"):
                study_pages.extend(
                    {
                        "document": path.name,
                        "page": n,
                        "sha256": hashlib.sha256(page.encode()).hexdigest(),
                    }
                    for n, page in enumerate(pages, 1)
                )
            elif path.name == "answer-key.pdf":
                keys.extend(pages)
        if self.study_evidence is not None and self.study_evidence != {"pages": study_pages}:
            raise ValueError("study page hashes differ from qualified proofs")
        if _pages(folder / COMBINED) != keys:
            raise ValueError(f"{COMBINED} differs from the five keys in exam order")

    def verify(self, archive: Path) -> None:
        if archive.suffix != ".zip":
            raise ValueError("expected a .zip file with a sibling release folder")
        folder = archive.with_suffix("")
        names = _contents(folder)
        desktop = folder / "desktop"
        if self.final and not desktop.exists():
            raise ValueError("final release requires desktop installers")
        installers = _desktop(desktop, self.commit) if desktop.exists() else {}
        if self.final:
            # desktop_files verifies the Linux AppImage reports. At release
            # time the embedded catalogues must also agree with the approved print set.
            reports = [path for path in installers.values() if path.name == "verification.json"]
            if not reports:
                raise ValueError("missing desktop verification reports")
            for path in reports:
                exams = load_json(path)["catalogue"]["exams"]
                if {row["id"]: row["hash"] for row in exams} != self.hashes:
                    raise ValueError(f"{path}: desktop catalogue differs from approved exam hashes")
        expected = {*self.documents, *installers, COMBINED}
        mismatch = names ^ (expected | {MANIFEST})
        if mismatch:
            raise ValueError(f"release folder inventory differs: {sorted(mismatch)}")
        _check_zip(archive, folder, names)
        manifest = folder / MANIFEST
        record = load_json(manifest)
        if not isinstance(record, dict) or record.get("final") is not self.final:
            raise ValueError("manifest final mode must agree with --final")
        if manifest.read_bytes() != self.manifest(folder, expected):
            raise ValueError(
                "MANIFEST.json differs from current commit, exam hashes or file inventory"
            )

        self.check_pdfs(folder)
        subprocess.run(
            ["node", "app/scripts/check-no-python.mjs", "--release", archive],
            check=True,
            cwd=self.root,
        )
        exam_count = len(FORMS) * len(pdf.DOCUMENTS)
        print(
            f"Verified {len(names)} ZIP members, {len(expected)} manifest entries, "
            f"{len(self.hashes)} exam hashes, {exam_count} exam PDFs, "
            f"{len(self.documents) - exam_count} study PDFs, 1 combined key, "
            f"{len(installers)} desktop files"
        )

    def build(self, output: Path, desktop: Path | None) -> None:
        sources = dict(self.documents)
        if desktop is not None:
            sources.update(_desktop(desktop, self.commit))
        archive = output.with_name(output.name + ".zip")
        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output.parent, prefix=".apcy-") as stage:
            folder = Path(stage) / "release"
            staged = Path(stage) / "release.zip"
            for name, source in sources.items():
                _safe_name(name)
                _regular(source)
                target = folder / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
            keys = [folder / exam / "answer-key.pdf" for exam in FORMS]
            subprocess.run(
                [
                    "qpdf",
                    "--empty",
                    "--deterministic-id",
                    "--pages",
                    *keys,
                    "--",
                    folder / COMBINED,
                ],
                check=True,
            )
            names = {*sources, COMBINED}
            (folder / MANIFEST).write_bytes(self.manifest(folder, names))
            _write_zip(staged, folder, names | {MANIFEST})
            self.verify(staged)
            _publish(staged, archive, names | {MANIFEST})
        print(f"Built {'final' if self.final else 'rehearsal'} release: {archive}")


def main(args: argparse.Namespace) -> int:
    if args.action == "candidate":
        from apcy import release_candidate

        return release_candidate.main(args)

    root = Path.cwd()
    try:
        proofs = (args.proofs or Path("build")).absolute()
        build = args.action == "build"
        if build and args.final and args.desktop is None:
            raise ValueError("--desktop is required for --final")
        release = Release(
            root,
            _commit(root),
            args.final,
            _hashes(root, proofs, args.final),
            _documents(root, proofs, args.final),
            _qualify(root, proofs, args.final) if build or args.final or args.proofs else None,
        )
        if build:
            release.build(args.output.absolute(), args.desktop and args.desktop.absolute())
        else:
            release.verify(args.archive.absolute())
    except (
        OSError,
        ValueError,
        LoadError,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
        zipfile.LargeZipFile,
        zlib.error,
        ImportError,
        RuntimeError,
    ) as error:
        print(f"release: {error}", file=sys.stderr)
        return 1
    return 0
