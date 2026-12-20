"""Exercise the public release commands without requiring PDF or desktop tools in core CI."""

import hashlib
import json
import os
import stat
import subprocess
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest
from apcy import cli
from apcy import release_archive as release
from apcy.pdf import DOCUMENTS
from apcy.release import FORMS

COMMIT = "1" * 40
HASHES = {exam: str(number) * 64 for number, exam in enumerate(FORMS, 1)}
STUDY = ("unit-1", "plan")
DESKTOP = "linux/Practice.AppImage"


def invoke(monkeypatch, *arguments, status=0):
    monkeypatch.setattr(sys, "argv", ["apcy", "release", *map(str, arguments)])
    with pytest.raises(SystemExit) as result:
        cli.main()
    assert result.value.code == status


def snapshot(root):
    return {
        path: (path.stat().st_mtime_ns, hashlib.sha256(path.read_bytes()).digest())
        for path in root.rglob("*")
        if path.is_file()
    }


def repack(folder, edit=lambda files: None):
    """Allow defects to reach the PDF checks with matching bytes and fresh digests."""
    manifest_file = folder / "MANIFEST.json"
    record = json.loads(manifest_file.read_bytes())
    for row in record["files"]:
        data = (folder / row["name"]).read_bytes()
        row.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
    edit(record)
    manifest_file.write_bytes((json.dumps(record, sort_keys=True, indent=2) + "\n").encode())
    with zipfile.ZipFile(folder.with_suffix(".zip"), "w") as bundle:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(folder))


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """Small stand-ins for qualified proofs. Each key page identifies its source."""
    monkeypatch.chdir(tmp_path)
    output = tmp_path / "build/release"
    result = SimpleNamespace(
        folder=output, archive=output.with_suffix(".zip"), scans=[], approvals=[], reject=False
    )
    for source in [*FORMS, "fx-full", "study"]:
        proof = tmp_path / "build" / source / "pdf"
        proof.mkdir(parents=True)
        for stem in STUDY if source == "study" else DOCUMENTS:
            (proof / f"{stem}.pdf").write_bytes(f"{source} {stem}\f".encode())
    installer = tmp_path / "installers" / DESKTOP
    installer.parent.mkdir(parents=True)
    installer.write_bytes(b"installer\x00")
    catalogue = [{"id": key, "hash": value} for key, value in HASHES.items()]
    installer.with_name("verification.json").write_text(
        json.dumps({"catalogue": {"exams": catalogue}})
    )
    study = tmp_path / "build/study/pdf"
    (study / "sources.json").write_text("{}")
    pages = [
        {
            "document": f"{stem}.pdf",
            "page": 1,
            "sha256": hashlib.sha256(f"study {stem}".encode()).hexdigest(),
        }
        for stem in STUDY
    ]
    (study / "pages.json").write_text(json.dumps({"pages": pages, "reference_outputs": {}}))
    monkeypatch.setattr(release.pdf.study, "inventory", lambda root: dict.fromkeys(STUDY, ()))
    monkeypatch.setattr(release.pdf.study, "documents", lambda root, inputs: {})
    monkeypatch.setattr(release.pdf, "render", lambda *args, check: 0 if check else 1)
    monkeypatch.setattr(release.assemble, "_records", lambda root: ())
    monkeypatch.setattr(release.assemble, "_hash_report", lambda: {"exam_hash": "f" * 64})

    def verify_final(root, proofs):
        result.approvals.append((root, proofs))
        return HASHES

    def desktop_files(directory, commit):
        assert commit == COMMIT
        return [directory / DESKTOP, directory / "linux/verification.json"]

    monkeypatch.setitem(
        sys.modules, "apcy.release_final", SimpleNamespace(verify_final=verify_final)
    )
    monkeypatch.setitem(
        sys.modules, "apcy.release_desktop", SimpleNamespace(desktop_files=desktop_files)
    )

    def check_output(command, **kwargs):
        if command[0] == "git":
            return COMMIT + "\n"
        if command[0] == "pdfinfo":
            data = command[1].read_bytes()
            author = "Writer" if b"Author" in data else "Practice"
            return f"Author: {author}\nPages: {data.count(b'\f')}\nPage size: (A4)\n"
        assert command[0] == "pdftotext"
        return command[-2].read_bytes().decode()

    def run(command, *, check, **kwargs):
        assert check
        if command[0] == "qpdf":
            keys = command[command.index("--pages") + 1 : command.index("--")]
            command[-1].write_bytes(b"".join(path.read_bytes() for path in keys))
        else:
            assert command[:3] == ["node", "app/scripts/check-no-python.mjs", "--release"]
            result.scans.append(command[3].read_bytes())
            if result.reject:
                raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(
        release,
        "subprocess",
        SimpleNamespace(
            check_output=check_output, run=run, CalledProcessError=subprocess.CalledProcessError
        ),
    )
    return result


@pytest.fixture
def built(tree, monkeypatch):
    invoke(monkeypatch, "build")
    return tree


def test_rehearsal_exact_repeatable_read_only(built, monkeypatch, tmp_path, capsys):
    record = json.loads((built.folder / "MANIFEST.json").read_bytes())
    assert record["commit"] == COMMIT
    assert record["final"] is False
    assert record["exam_hashes"] == dict.fromkeys(FORMS, "f" * 64)
    names = {f"{exam}/{stem}.pdf" for exam in FORMS for stem in DOCUMENTS}
    names.update(f"study/{stem}.pdf" for stem in STUDY)
    names.add("all-keys.pdf")
    assert [row["name"] for row in record["files"]] == sorted(names)
    data = built.archive.read_bytes()
    with zipfile.ZipFile(built.archive) as bundle:
        assert bundle.namelist() == sorted(names | {"MANIFEST.json"})
        for row in record["files"]:
            content = bundle.read(row["name"])
            assert row["size"] == len(content)
            assert row["sha256"] == hashlib.sha256(content).hexdigest()
        assert bundle.read("all-keys.pdf") == b"fx-full answer-key\f" * 5
    before = snapshot(tmp_path)
    invoke(monkeypatch, "check", built.archive)
    assert before == snapshot(tmp_path)
    assert "35 exam PDFs, 2 study PDFs, 1 combined key" in capsys.readouterr().out
    invoke(monkeypatch, "build")
    assert built.archive.read_bytes() == data
    assert built.scans == [data] * 3


@pytest.mark.parametrize(
    "defect",
    ["bytes", "missing", "extra", "duplicate", "link", "../a.pdf", "/a.pdf", "C:/x", r"a\..\x"],
)
def test_zip_mismatch_or_unsafe_member(built, monkeypatch, defect):
    with zipfile.ZipFile(built.archive) as bundle:
        members = [(info, bundle.read(info)) for info in bundle.infolist()]
    info, data = members.pop()
    with zipfile.ZipFile(built.archive, "w") as bundle:
        for member, content in members:
            bundle.writestr(member, content)
        if defect == "bytes":
            bundle.writestr(info, b"X" + data[1:])
        elif defect == "link":
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            bundle.writestr(info, data)
        elif defect != "missing":
            bundle.writestr(info, data)
            if defect == "duplicate":
                with pytest.warns(UserWarning, match="Duplicate"):
                    bundle.writestr(info.filename, data)
            else:
                bundle.writestr("extra.pdf" if defect == "extra" else defect, b"other")
    invoke(monkeypatch, "check", built.archive, status=1)


@pytest.mark.parametrize(
    ("seed", "reason"),
    [
        (b"Author\f", "non-neutral PDF metadata"),
        ("bad\ufffdtext\f".encode(), "invalid character"),
        (b"   \f", "no text"),
    ],
)
def test_resealed_bad_pdf(built, monkeypatch, capsys, seed, reason):
    (built.folder / "study/plan.pdf").write_bytes(seed)
    repack(built.folder)
    invoke(monkeypatch, "check", built.archive, status=1)
    assert reason in capsys.readouterr().err


@pytest.mark.parametrize("name", ["Bluebook.pdf", "scratchpad/x.pdf", "source.txt", "extra.exe"])
def test_unexpected_folder_file(built, monkeypatch, capsys, name):
    target = built.folder / name
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(b"extra")
    repack(built.folder)
    invoke(monkeypatch, "check", built.archive, status=1)
    assert ("inventory" if name.endswith(".exe") else "forbidden") in capsys.readouterr().err


def test_folder_symlink(built, monkeypatch):
    target = built.folder / "study/plan.pdf"
    target.unlink()
    target.symlink_to(built.folder.parent / "study/pdf/plan.pdf")
    invoke(monkeypatch, "check", built.archive, status=1)


@pytest.mark.parametrize("field", ["final", "commit", "exam_hashes", "files", "size", "sha256"])
def test_manifest_tampering(built, monkeypatch, field):
    def edit(record):
        if field in {"size", "sha256"}:
            record["files"][0][field] = 0
        elif field == "files":
            record["files"].pop()
        elif field == "exam_hashes":
            record[field] = HASHES
        elif field == "commit":
            record[field] = "2" * 40
        else:
            record["final"] = True

    repack(built.folder, edit)
    invoke(monkeypatch, "check", built.archive, status=1)


def test_combined_key_is_all_five(built, monkeypatch, capsys):
    (built.folder / "all-keys.pdf").write_bytes(b"fx-full answer-key\f")
    repack(built.folder)
    invoke(monkeypatch, "check", built.archive, status=1)
    assert "five keys" in capsys.readouterr().err


def test_final_requires_desktop_and_verifies_current_proofs(tree, tmp_path, monkeypatch):
    invoke(monkeypatch, "build", "--final", status=1)
    assert not tree.archive.exists()
    invoke(monkeypatch, "build", "--final", "--desktop", "installers")
    record = json.loads((tree.folder / "MANIFEST.json").read_bytes())
    assert record["final"] is True
    assert record["exam_hashes"] == HASHES
    with zipfile.ZipFile(tree.archive) as bundle:
        assert bundle.read("desktop/" + DESKTOP) == b"installer\x00"
        assert bundle.read("all-keys.pdf") == b"".join(f"{x} answer-key\f".encode() for x in FORMS)
    invoke(monkeypatch, "check", tree.archive, status=1)
    invoke(monkeypatch, "check", tree.archive, "--final")
    assert tree.approvals == [(tmp_path, tmp_path / "build")] * 2
    (tree.folder / "exam-4/section-i.pdf").write_bytes(b"fx-full section-i\f")
    repack(tree.folder)
    invoke(monkeypatch, "check", tree.archive, "--final", status=1)


def test_rehearsal_cannot_pass_as_final(built, monkeypatch):
    invoke(monkeypatch, "check", built.archive, "--final", status=1)


def test_empty_desktop_catalogue_only_allowed_for_rehearsal(built, monkeypatch, capsys):
    Path("installers/linux/verification.json").write_text('{"catalogue":{"exams":[]}}')
    invoke(monkeypatch, "build", "--desktop", "installers")
    prior = built.archive.read_bytes()
    invoke(monkeypatch, "build", "--final", "--desktop", "installers", status=1)
    assert "desktop catalogue differs" in capsys.readouterr().err
    assert built.archive.read_bytes() == prior


@pytest.mark.parametrize(
    "file,seed",
    [("sources.json", '{"extra":"0"}'), ("pages.json", "null"), ("pages.json", '{"pages":[]}')],
)
def test_study_proofs_are_bound_to_sources_and_pages(built, monkeypatch, file, seed):
    (built.folder.parent / "study/pdf" / file).write_text(seed)
    invoke(monkeypatch, "check", built.archive, "--proofs", "build", status=1)
    invoke(monkeypatch, "build", "--output", "other", status=1)
    assert not Path("other.zip").exists()


def test_build_protects_existing_unrelated_data(built, monkeypatch, tmp_path):
    (built.folder / "notes.txt").write_text("Keep")
    before = snapshot(tmp_path)
    invoke(monkeypatch, "build", status=1)
    assert snapshot(tmp_path) == before


def test_final_approval_failure_prevents_build_and_check(tree, monkeypatch, capsys):
    invoke(monkeypatch, "build", "--final", "--desktop", "installers")

    def no_clearance(root, proofs):
        raise ValueError("missing approval")

    monkeypatch.setattr(sys.modules["apcy.release_final"], "verify_final", no_clearance)
    invoke(monkeypatch, "build", "--final", "--desktop", "installers", status=1)
    invoke(monkeypatch, "check", tree.archive, "--final", status=1)
    assert capsys.readouterr().err.count("missing approval") == 2
    assert len(tree.scans) == 1


def test_both_commands_fail_closed_on_scanner_errors(built, monkeypatch, tmp_path):
    built.reject = True
    before = snapshot(tmp_path)
    invoke(monkeypatch, "check", built.archive, status=1)
    invoke(monkeypatch, "build", "--output", "new", status=1)
    assert len(built.scans) == 3
    assert snapshot(tmp_path) == before


def test_pdf_environment(tmp_path, monkeypatch, capsys):
    if "APCY_PDF_PROOFS" not in os.environ:
        pytest.skip("requires ENV-PDF with study and fx-full proofs and the release scanner")
    proofs = Path(os.environ["APCY_PDF_PROOFS"])
    if not all((proofs / name / "pdf").is_dir() for name in ("study", "fx-full")):
        pytest.skip("release needs both study and fx-full proofs")
    folder = tmp_path / "release"
    archive = folder.with_suffix(".zip")
    invoke(monkeypatch, "build", "--output", folder, "--proofs", proofs)
    assert len(json.loads((folder / "MANIFEST.json").read_bytes())["files"]) == 35 + 136 + 1
    before = snapshot(tmp_path)
    invoke(monkeypatch, "check", archive)
    assert snapshot(tmp_path) == before
    booklet = folder / "study/plan.pdf"
    original = booklet.read_bytes()
    assert b"/Author (Practice)" in original
    booklet.write_bytes(original.replace(b"/Author (Practice)", b"/Author (A Writer)"))
    repack(folder)
    invoke(monkeypatch, "check", archive, status=1)
    assert "non-neutral PDF metadata" in capsys.readouterr().err
