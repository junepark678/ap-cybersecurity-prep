"""Fast study print contracts and end-to-end checks in the qualification image."""

import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

import pytest
from apcy.pdf import default_output, is_study, render
from apcy.pdf.study import (
    StudyDocument,
    destination,
    documents,
    inventory,
    previous_reference_outputs,
)
from apcy.pdf.study_checks import check_bounds, check_links, check_literals
from apcy.study import guide_files

ROOT = Path("study")


def test_study_named_exam_keeps_collection_proofs_separate(tmp_path):
    exam = tmp_path / "exams" / "study"
    exam.mkdir(parents=True)
    (exam / "manifest.yaml").write_text("exam: study")
    assert not is_study(exam)
    assert is_study(ROOT)
    for paper in ("a4", "letter"):
        assert default_output(exam, paper) != default_output(ROOT, paper)
    for target, marker in [(exam, "sources.json"), (ROOT, "key.csv")]:
        output = tmp_path / marker.split(".")[0]
        output.mkdir()
        files = [output / name for name in (marker, "pages.json", "plan.pdf", "section-i.pdf")]
        for path in files:
            path.write_bytes(b"prior proof")
        assert render(target, output, "a4", False) == 1
        assert all(path.read_bytes() == b"prior proof" for path in files)
        assert not (output / "failed").exists()


def test_print_inventory_covers_every_student_page_once():
    books = inventory(ROOT)
    sources = [path for paths in books.values() for path in paths]
    assert len(sources) == len(set(sources))
    assert set(sources) == {path.relative_to(ROOT) for path in guide_files(ROOT)}
    assert len(books) == 5 + 4 + 3 + 24 + 100
    assert set(books) >= {"checklist", "glossary", "plan", "numeric-to-string-seed-158-12"}
    for paths in books.values():
        if paths[0].parts[0] == "drills":
            sheet, key = paths
            assert key.parent == sheet.parent
            assert key.name == (
                "answers.md" if sheet.name == "worksheet.md" else sheet.stem + "-answers.md"
            )


def test_missing_drill_invalidates_old_build_without_touching_other_files(tmp_path):
    root = tmp_path / "study"
    root.mkdir()
    output = tmp_path / "proofs"
    output.mkdir()
    for file in ("pages.json", "topic-2.1.pdf", "keep.txt"):
        (output / file).write_text("previous")
    assert render(root, output, "a4", False) == 1
    assert not (output / "pages.json").exists()
    assert not (output / "topic-2.1.pdf").exists()
    assert (output / "keep.txt").read_text() == "previous"
    before = sorted(output.rglob("*"))
    assert render(root, output, "a4", True) == 1
    assert sorted(output.rglob("*")) == before


def publication(references: dict[str, bytes]) -> bytes:
    documents = {"plan.pdf", *(f"{Path(name).stem}.pdf" for name in references)}
    pages = [
        {"document": name, "page": 1, "sha256": hashlib.sha256(name.encode()).hexdigest()}
        for name in sorted(documents)
    ]
    outputs = {
        name: {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        for name, content in references.items()
    }
    return json.dumps({"pages": pages, "reference_outputs": outputs}).encode()


@pytest.mark.parametrize("variant", ["tampered-sources", "malformed-pages", "external-symlink"])
def test_unpublished_reference_files_survive_failed_render(tmp_path, capsys, variant):
    root = tmp_path / "study"
    (root / "reference").mkdir(parents=True)
    source = root / "reference/keep.md"
    external = tmp_path / "external.pdf"
    external.write_bytes(b"external")
    if variant == "external-symlink":
        source.symlink_to(external)
    output = tmp_path / "proofs"
    (output / "failed").mkdir(parents=True)
    prior = b"prior reference proof"
    digest = hashlib.sha256(b"reference source").hexdigest()
    (output / "sources.json").write_text(json.dumps({
        "reference/permissions.md": digest, "reference/keep.md": digest,
    }))
    (output / "pages.json").write_bytes(
        b"{" if variant == "malformed-pages" else publication({"permissions.pdf": prior})
    )
    (output / "permissions.pdf").write_bytes(prior)
    unrelated = {
        "keep.pdf": b"unrelated PDF",
        "keep.log": b"unrelated log",
        "failed/keep.pdf": b"unrelated staged PDF",
    }
    for name, contents in unrelated.items():
        path = output / name
        if variant == "external-symlink" and name == "keep.pdf":
            path.symlink_to(external)
            unrelated[name] = external.read_bytes()
        else:
            path.write_bytes(contents)

    assert render(root, output, "a4", False) == 1
    assert "plan.md" in capsys.readouterr().err
    assert not (output / "pages.json").exists()
    assert json.loads((output / "render-check.json").read_text())["failures"] == 1
    actual = {
        name: (output / name).read_bytes()
        for name in unrelated if (output / name).exists()
    }
    assert actual == unrelated
    if variant == "external-symlink":
        assert (output / "keep.pdf").is_symlink()
        assert external.read_bytes() == b"external"


@pytest.mark.parametrize("record_staged", [False, True], ids=["unrecorded-stage", "recorded-stage"])
def test_modified_published_reference_is_kept_with_warning(tmp_path, capsys, record_staged):
    root = tmp_path / "study"
    root.mkdir()
    output = tmp_path / "proofs"
    (output / "failed").mkdir(parents=True)
    original = b"prior reference proof"
    (output / "sources.json").write_text(json.dumps({"reference/permissions.md": "a" * 64}))
    recorded = {"permissions.pdf": original}
    if record_staged:
        recorded["failed/permissions.pdf"] = original
    (output / "pages.json").write_bytes(publication(recorded))
    changed = output / "permissions.pdf"
    changed.write_bytes(b"other reference proof")
    staged = output / "failed/permissions.pdf"
    staged.write_bytes(original)

    assert render(root, output, "a4", False) == 1
    assert changed.read_bytes() == b"other reference proof"
    if record_staged:
        assert not staged.exists()
    else:
        assert staged.read_bytes() == original
    warning = capsys.readouterr().err
    assert "warning" in warning.lower()
    assert str(changed) in warning


@pytest.mark.parametrize("failure", ["dangling", "directory", "loop"])
@pytest.mark.parametrize("published", [True, False], ids=["published-reference", "new-reference"])
def test_bad_reference_invalidates_previous_proofs(tmp_path, capsys, failure, published):
    root = tmp_path / "study"
    shutil.copytree(ROOT, root)
    old_reference = root / "reference/permissions.md"
    digest = hashlib.sha256(old_reference.read_bytes()).hexdigest()
    bad = old_reference if published else root / "reference/keep.md"
    if published:
        bad.unlink()
    if failure == "directory":
        bad.mkdir()
    else:
        bad.symlink_to("missing.md" if failure == "dangling" else bad.name)
    output = tmp_path / "proofs"
    output.mkdir()
    previous = {
        "pages.json": publication({
            "permissions.pdf": b"prior reference proof", "permissions.log": b"prior reference log",
        }),
        "sources.json": json.dumps({"reference/permissions.md": digest}).encode(),
        "render-check.json": b'{"failures": 0, "checks": []}',
        "plan.pdf": b"prior proof",
        "permissions.pdf": b"prior reference proof",
        "permissions.log": b"prior reference log",
        "keep.txt": b"unrelated file",
    }
    unrelated = {
        "keep.pdf": b"unrelated PDF",
        "keep.log": b"unrelated log",
        "failed/keep.pdf": b"unrelated staged PDF",
    }
    (output / "failed").mkdir()
    for name, content in (previous | unrelated).items():
        (output / name).write_bytes(content)

    assert render(root, output, "a4", True) == 1
    assert {
        path.relative_to(output).as_posix(): path.read_bytes()
        for path in output.rglob("*")
        if path.is_file()
    } == previous | unrelated
    assert str(bad) in capsys.readouterr().err

    assert render(root, output, "a4", False) == 1
    assert str(bad) in capsys.readouterr().err
    for name in ("pages.json", "sources.json", "plan.pdf", "permissions.pdf", "permissions.log"):
        assert not (output / name).exists()
    assert json.loads((output / "render-check.json").read_text())["failures"] == 1
    assert (output / "keep.txt").read_bytes() == previous["keep.txt"]
    for name, content in unrelated.items():
        path = output / name
        assert path.exists(), name
        assert path.read_bytes() == content


@pytest.mark.parametrize("failure", ["legacy", "digest", "traversal", "symlink", "unpublished"])
def test_invalid_reference_inventory_confers_no_cleanup_ownership(tmp_path, failure):
    marker = tmp_path / "pages.json"
    data = json.loads(publication({"keep.pdf": b"keep"}))
    if failure == "legacy":
        del data["reference_outputs"]
    elif failure == "digest":
        data["reference_outputs"]["keep.pdf"]["sha256"] = "bad"
    elif failure == "traversal":
        data["reference_outputs"]["../keep.pdf"] = data["reference_outputs"].pop("keep.pdf")
    elif failure == "unpublished":
        data["pages"] = [row for row in data["pages"] if row["document"] != "keep.pdf"]
    elif failure == "symlink":
        target = tmp_path / "elsewhere.json"
        target.write_text(json.dumps(data))
        marker.symlink_to(target)
    if failure != "symlink":
        marker.write_text(json.dumps(data))
    assert previous_reference_outputs(tmp_path) == {}


def test_cross_document_fragments_and_pdf_annotations(tmp_path):
    a, b = Path("first.md"), Path("second.md")
    (tmp_path / a).write_text("# One\n\n[Here](#one) and [there](second.md#two-1)")
    (tmp_path / b).write_text("# Two\n\n## Two")
    books = {"first": (a,), "second": (b,)}
    first = documents(tmp_path, books)["first"]
    local = destination(a, "one")
    remote = destination(b, "two-1")
    assert first.links == [("first", local), ("second", remote)]
    annotations = f"-\t{local}\nsecond.pdf\t{remote}\n"
    check_links(first, annotations)
    for bad in ("", annotations.replace(".pdf", ".md"), annotations.replace(remote, local)):
        with pytest.raises(ValueError):
            check_links(first, bad)
    (tmp_path / b).write_text("# Two")
    with pytest.raises(ValueError, match="missing destination"):
        documents(tmp_path, books)


def test_long_commands_and_page_bounds():
    source = Path("guide.md")
    doc = StudyDocument("guide", (source,), {source: "guide"})
    command = r"\input{file}%_&" * 15
    doc.append(source, f"# Guide\n\n~~~text\n{command}\n~~~")
    raw = "".join(node["c"][1] for node in doc.inlines if node["t"] == "RawInline")
    assert r"\input" not in raw and raw.count(r"\literal{→}") == 2
    check_literals(doc.literals, [command[:86], "→" + command[86:]])
    with pytest.raises(ValueError, match="damaged"):
        check_literals(doc.literals, [command[:-1]])
    page = ElementTree.fromstring('<page width="595"><word xMin="54" xMax="541">ok</word></page>')
    check_bounds(page, compact=False)
    page[0].set("xMax", "544")
    with pytest.raises(ValueError, match="outside"):
        check_bounds(page, compact=False)


@pytest.fixture
def proofs() -> Path:
    if "APCY_PDF_PROOFS" not in os.environ:
        pytest.skip("requires study PDF qualification")
    return Path(os.environ["APCY_PDF_PROOFS"]) / "study" / "pdf"


def test_all_printed_pages_have_matching_proofs(proofs):
    books = inventory(ROOT)
    assert {path.stem for path in proofs.glob("*.pdf")} == books.keys()
    report = json.loads((proofs / "render-check.json").read_text())
    assert report["failures"] == 0
    checks = {(row["check"], row["subject"]) for row in report["checks"] if row["ok"]}
    publication_manifest = json.loads((proofs / "pages.json").read_text())
    manifest = publication_manifest["pages"]
    reference_files = {
        name + ext
        for name, sources in books.items()
        if sources[0].parts[0] == "reference"
        for ext in (".pdf", ".log")
    }
    assert publication_manifest["reference_outputs"] == {
        name: {
            "size": (proofs / name).stat().st_size,
            "sha256": hashlib.sha256((proofs / name).read_bytes()).hexdigest(),
        }
        for name in reference_files
    }
    counts = Counter(row["document"] for row in manifest)
    assert len(list((proofs / "images").glob("*.png"))) == len(manifest)
    expected = []
    for name, sources in books.items():
        pdf = proofs / f"{name}.pdf"
        for check in ("typeset", "latex", "fonts", "metadata", "text", "links", "layout"):
            assert (check, pdf.name) in checks
        output = subprocess.check_output(["pdftotext", "-layout", "-eol", "unix", pdf, "-"])
        pages = output.removesuffix(b"\f").split(b"\f")
        if sources[0].parent == Path("reference"):
            assert 1 <= len(pages) <= 4
        if len(sources) == 2:
            assert ("answers", pdf.name) in checks
            key = (ROOT / sources[1]).read_text()
            title = key.splitlines()[0].removeprefix("# ")
            assert title.encode() not in pages[0]
            assert title.encode() in b"".join(pages[1:])
            if "generated" in sources[0].parts:
                printed = "".join(output.decode().split(title)[1].split())
                answers = re.findall(r"^\d+\. \*\*`(.*?)`\*\*", key, re.MULTILINE)
                assert len(answers) == 12
                for i, answer in enumerate(answers, 1):
                    entry = f"{i}." + "".join(answer.split())
                    assert entry in printed, (pdf.name, entry)
                    printed = printed.split(entry, 1)[1]
        if name.startswith("rule-swap-"):
            # Each problem states one row move; the old swap pairs are gone (#321).
            assert "↔".encode() not in output
            moves = re.findall(rb"Move\s+rule\s+\d+\s+immediately\s+before\s+rule\s+\d+\.", output)
            assert len(moves) == 12, pdf.name
        for number, page in enumerate(pages, 1):
            expected.append(
                {"document": pdf.name, "page": number, "sha256": hashlib.sha256(page).hexdigest()}
            )
            assert ("page", f"{pdf.name}#{number}") in checks
            digits = len(str(counts[pdf.name]))
            image = proofs / "images" / f"{name}-{number:0{digits}d}.png"
            with image.open("rb") as stream:
                header = stream.read(24)
            assert header.startswith(b"\x89PNG\r\n\x1a\n")
            assert struct.unpack(">II", header[16:]) == (1241, 1754)  # A4 at 150 dpi
    assert manifest == expected


def test_topic_questions_and_keys_in_print_order(proofs):
    for worksheet in ROOT.glob("drills/unit-*/topic-*/worksheet.md"):
        pdf = proofs / (worksheet.parent.name + ".pdf")
        printed = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], text=True)
        key = worksheet.with_name("answers.md").read_text()
        questions = re.findall(r"## Question (\d+)", worksheet.read_text())
        prompts, answers = printed.split(key.splitlines()[0].removeprefix("# "))
        assert re.findall(r"Question (\d+)", prompts) == questions
        assert "•" not in prompts
        assert re.findall(r"Question \d+ • [A-D]", answers) == re.findall(
            r"Question \d+ • [A-D]", key
        )


@pytest.mark.parametrize("book", ["checklist", "glossary"])
def test_lookup_entries_stay_with_their_links(proofs, book):
    pdf = proofs / f"{book}.pdf"
    output = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], text=True)
    headings = {
        s[3:] for s in (ROOT / f"{book}.md").read_text().splitlines() if s.startswith("## ")
    }
    for page in output.removesuffix("\f").split("\f")[1:]:
        # The first line after the running head starts a section or a new entry.
        first = page.strip().split("\n", 1)[1].strip().splitlines()[0].strip()
        assert first in headings or first.startswith(("LO-", "•"))
