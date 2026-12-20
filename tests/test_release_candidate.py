"""Exercise candidate staging and checking with synthetic Git trees and artifacts."""

import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest
from apcy import council, release_candidate, release_candidate_files, release_desktop
from apcy import release_archive as archive
from apcy.release import FORMS
from apcy.release_candidate import LEDGER, RECORD
from apcy.release_final import CANDIDATES
from test_release_archive import invoke

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "exams/fixtures/fx-mini"
VERSIONS = {
    "Python": "3.12.13",
    "uv": "0.11.29",
    "Node": "24.11.1",
    "pnpm": "10.24.0",
    "Rust": "1.93.0",
    "Playwright": "1.57.0",
    "TeX image": "sha256:" + "a" * 64,
    "Alpine image": "sha256:" + "b" * 64,
}
COMMANDS = {
    "content": "python3.12 tools/verify_local.py --job content",
    "guard": "python3.12 tools/verify_local.py --job guard",
    "app": "pnpm -C app test",
    "app-e2e": "pnpm -C app exec playwright test | tee e2e.log",
    "pdf": "TARGET=all bash .github/qualify-pdf.sh",
    "release": (
        "MODE=final bash .github/release-render.sh && uv run apcy release check release.zip --final"
    ),
    "desktop-smoke": "tools/desktop-linux.sh smoke",
    "desktop-bundle": "tools/desktop-linux.sh evidence desktop",
}


def git(root, *args):
    return subprocess.check_output(
        ["git", *args],
        cwd=root,
        text=True,
        env={
            **os.environ,
            "GIT_AUTHOR_DATE": "2026-12-20T00:00:00Z",
            "GIT_COMMITTER_DATE": "2026-12-20T00:00:00Z",
        },
    ).strip()


def commit(root, message):
    git(root, "add", "--all")
    git(root, "commit", "-qm", message)
    return git(root, "rev-parse", "HEAD")


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


@pytest.fixture
def tree(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Synthetic")
    git(root, "config", "user.email", "synthetic@example.invalid")
    shutil.copyfile(ROOT / ".gitignore", root / ".gitignore")
    study = root / "study"
    for sources in archive.pdf.study.inventory(study).values():
        for source in sources:
            path = study / source
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Synthetic study source\n")
    tracked_reference = study / "reference/build/tracked.md"
    tracked_reference.parent.mkdir(parents=True)
    tracked_reference.write_text("Study reference tracked at the candidate commit\n")
    git(root, "add", "-f", str(tracked_reference))
    write_json(root / "exams/released.yaml", {"exams": FORMS})
    for exam in FORMS:
        for row in sorted(FIXTURE.rglob("*")):
            if row.is_file() and row.name != "package.json":
                file = (
                    root / "exams" / exam / str(row.relative_to(FIXTURE)).replace("fx-mini", exam)
                )
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(
                    row.read_text().replace("fx-mini", exam).replace("Fixture exam, mini", exam)
                )
    hashes = release_candidate._exam_hashes(root)
    pairs = [{"exam": exam, "exam_hash": digest} for exam, digest in hashes.items()]
    rounds = [
        {
            "stage": stage,
            "exams": pairs,
            "scores": dict.fromkeys(council.BATCH_SCORE_KEYS, 100),
            "date": "2026-12-20",
            "reviewer_model": "synthetic",
            "findings": [],
            "report": "reviews/synthetic.md",
        }
        for stage in council.STAGES
    ]
    write_json(root / LEDGER, {"rounds": rounds})
    (root / "reviews/synthetic.md").write_text("Synthetic review\n")
    (root / "product.txt").write_text("Product at the candidate commit\n")
    head = commit(root, "Synthetic candidate")

    private = tmp_path / "private"
    desktop = private / "desktop"
    intake = desktop / f"desktop-{head}-Linux-x86_64"
    intake.mkdir(parents=True)
    image = intake / release_desktop._PACKAGE
    image.write_bytes(b"synthetic image bytes")
    image.with_name(release_desktop._NOTICES).write_text("Synthetic licence notices\n")
    write_json(
        image.with_name("verification.json"),
        {"catalogue": {"exams": [{"id": exam, "hash": digest} for exam, digest in hashes.items()]}},
    )
    for name in ("appimage-inventory.json", "appimage-verification.json"):
        write_json(image.with_name(name), {"report": name})
    desktop_files = sorted(intake.iterdir())

    def verified_desktop(directory, revision):
        assert directory == desktop and revision == head
        return desktop_files

    scans = []
    monkeypatch.setattr(release_desktop, "desktop_files", verified_desktop)
    monkeypatch.setattr(release_candidate_files, "check_appimage_files", scans.append)
    build = private / "release"
    documents = archive._documents(root, Path(), final=True)
    names = {*documents, archive.COMBINED}
    for name in names:
        path = build / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"Synthetic PDF for {name}\n")
    for path in desktop_files:
        name = "desktop/" + path.relative_to(desktop).as_posix()
        target = build / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        names.add(name)
    bundle = build.with_suffix(".zip")
    builder = archive.Release(root, head, True, hashes, documents, None)
    (build / archive.MANIFEST).write_bytes(builder.manifest(build, names))
    archive._write_zip(bundle, build, names | {archive.MANIFEST})

    runs = {}
    for number, (job, command) in enumerate(COMMANDS.items(), 1):
        log = Path("logs") / f"{job}.log"
        (private / log).parent.mkdir(exist_ok=True)
        (private / log).write_text(f"Synthetic {job} successful run at {head}\n")
        images = {}
        if job in {"pdf", "release"}:
            images["tex"] = VERSIONS["TeX image"]
        if job.startswith("desktop-"):
            images["fedora45"] = "sha256:" + "d" * 64
        if job == "desktop-bundle":
            images["alpine"] = VERSIONS["Alpine image"]
        runs[job] = {
            "command": command,
            "images": images,
            "counts": {"passed": number, "failed": 0},
            "log": log.as_posix(),
            "exit_code": 0,
        }
    evidence = private / "evidence.json"
    write_json(
        evidence,
        {
            "commit": head,
            "artifact_dir": str(private),
            "pdf_target": "all",
            "tools": VERSIONS,
            "runs": runs,
        },
    )
    monkeypatch.chdir(root)
    monkeypatch.setenv(CANDIDATES, json.dumps(hashes))
    options = ("--bundle", bundle, "--desktop", desktop, "--evidence", evidence)
    return SimpleNamespace(
        root=root,
        head=head,
        record=root / RECORD,
        hashes=hashes,
        rounds=rounds,
        bundle=bundle,
        build=build,
        image=image,
        evidence=evidence,
        private=private,
        scans=scans,
        options=options,
    )


@pytest.fixture
def staged(tree, monkeypatch):
    invoke(monkeypatch, "candidate", *tree.options)
    return tree


def test_creates_checkable_record_and_allows_later_review_records(staged, monkeypatch):
    tree = staged
    original = tree.record.read_bytes()
    assert tree.scans == [tree.image]
    details, hashes = release_candidate._read_record(original.decode())
    assert hashes == tree.hashes
    assert details["Commit"] == tree.head
    assert details["Batch ledger SHA-256"] == archive._digest(tree.root / LEDGER)
    assert details["Batch ledger stage"] == "fable"
    assert details["Sibling file list SHA-256"] == archive._digest(tree.build / archive.MANIFEST)
    assert details["Bundle SHA-256"] == archive._digest(tree.bundle)
    assert details["AppImage SHA-256"] == archive._digest(tree.image)
    assert archive._digest(tree.private / "logs/app-e2e.log").encode() in original
    assert b"playwright test &#124; tee e2e.log" in original
    invoke(monkeypatch, "candidate", "--check", "--bundle", tree.bundle, "--appimage", tree.image)
    invoke(monkeypatch, "candidate", *tree.options, "--candidates", json.dumps(tree.hashes))
    write_json(tree.root / LEDGER, {"rounds": []})
    (tree.root / "reviews/acceptance.md").write_text("Synthetic acceptance evidence\n")
    (tree.root / "audits/text").mkdir(parents=True, exist_ok=True)
    (tree.root / "audits/text/recheck.md").write_text("Synthetic audit report\n")
    commit(tree.root, "Record candidate, review and audit results")
    shutil.rmtree(tree.build)
    invoke(monkeypatch, "candidate", "--check", "--bundle", tree.bundle, "--appimage", tree.image)
    assert tree.record.read_bytes() == original


def test_check_rejects_nonancestor_commit(staged, monkeypatch, capsys):
    tree = staged
    git(tree.root, "switch", "-qc", "side")
    foreign = commit(tree.root, "Side branch")
    git(tree.root, "switch", "-q", "main")
    tree.record.parent.mkdir(exist_ok=True)
    tree.record.write_text(
        git(tree.root, "show", f"{foreign}:{RECORD}").replace(tree.head, foreign) + "\n"
    )
    invoke(monkeypatch, "candidate", "--check", status=1)
    assert "not HEAD or an ancestor" in capsys.readouterr().err


@pytest.mark.parametrize("move", [None, "reviews", "audits"])
def test_check_rejects_product_changes(staged, monkeypatch, capsys, move):
    product = staged.root / "product.txt"
    if move:
        (staged.root / move).mkdir(exist_ok=True)
        product.rename(staged.root / move / "product.txt")
    else:
        product.write_text("Changed product\n")
    commit(staged.root, "Product changed")
    invoke(monkeypatch, "candidate", "--check", status=1)
    assert "product paths differ" in capsys.readouterr().err


def test_check_recomputes_exam_hashes(staged, monkeypatch, capsys):
    text = staged.record.read_text().replace(staged.hashes["exam-1"], "9" * 64)
    staged.record.write_text(text)
    invoke(monkeypatch, "candidate", "--check", status=1)
    assert "recorded exam hashes differ" in capsys.readouterr().err


def repack(tree):
    names = {
        path.relative_to(tree.build).as_posix() for path in tree.build.rglob("*") if path.is_file()
    }
    tree.bundle.unlink()
    archive._write_zip(tree.bundle, tree.build, names)


@pytest.mark.parametrize("mode", ["write", "check"])
@pytest.mark.parametrize("ignore", ["none", "local", "untracked", "repository"])
def test_rejects_untracked_study_input(tree, monkeypatch, capsys, mode, ignore):
    if mode == "check":
        invoke(monkeypatch, "candidate", *tree.options)
    source = (
        "study/reference/build/extra.md" if ignore == "repository" else "study/reference/extra.md"
    )
    extra = tree.root / source
    extra.parent.mkdir(parents=True, exist_ok=True)
    extra.write_text("Untracked study booklet source\n")
    if ignore == "local":
        (tree.root / ".git/info/exclude").write_text("study/reference/extra.md\n")
    elif ignore == "untracked":
        extra.with_name(".gitignore").write_text("*\n")
    if mode == "write":
        (tree.build / "study/extra.pdf").write_text("Untracked booklet\n")
        names = set(archive._contents(tree.build)) - {archive.MANIFEST}
        builder = archive.Release(tree.root, tree.head, True, tree.hashes, {}, None)
        (tree.build / archive.MANIFEST).write_bytes(builder.manifest(tree.build, names))
        repack(tree)
        args = tree.options
    else:
        args = ("--check",)
    invoke(monkeypatch, "candidate", *args, status=1)
    error = (
        f"study input not tracked at the candidate commit: {source}"
        if ignore == "repository"
        else "untracked product"
    )
    assert error in capsys.readouterr().err


def test_allows_untracked_records_and_generated_output(tree, monkeypatch):
    (tree.root / "build/study").mkdir(parents=True)
    (tree.root / "build/study/generated.pdf").touch()
    (tree.root / "build/study/.gitignore").touch()
    (tree.root / "reviews/untracked.md").touch()
    (tree.root / "audits").mkdir(exist_ok=True)
    (tree.root / "audits/untracked.md").touch()
    invoke(monkeypatch, "candidate", *tree.options)
    invoke(monkeypatch, "candidate", "--check")


@pytest.mark.parametrize(
    "row", ["Commit", "exam-2", "guard (verified-guard)", "TeX image", "Platform"]
)
def test_check_requires_each_row(staged, monkeypatch, capsys, row):
    contents = staged.record.read_text().splitlines(keepends=True)
    staged.record.write_text(
        "".join(line for line in contents if not line.startswith(f"| {row} |"))
    )
    invoke(monkeypatch, "candidate", "--check", status=1)
    assert "expected exactly these fields" in capsys.readouterr().err


@pytest.mark.parametrize("field, value", [("Log SHA-256", "Log SHA"), ("Linux", "Windows")])
def test_check_rejects_malformed_record(staged, monkeypatch, field, value):
    staged.record.write_text(staged.record.read_text().replace(field, value))
    invoke(monkeypatch, "candidate", "--check", status=1)


@pytest.mark.parametrize("flag, prop", [("--bundle", "bundle"), ("--appimage", "image")])
def test_check_rejects_each_wrong_artifact(staged, monkeypatch, capsys, flag, prop):
    artifact = getattr(staged, prop)
    artifact.write_bytes(artifact.read_bytes() + b"changed")
    invoke(monkeypatch, "candidate", "--check", flag, artifact, status=1)
    assert "SHA-256 differs from the candidate record" in capsys.readouterr().err


def test_check_rejects_self_consistent_hashes_for_mismatched_pair(staged, monkeypatch, capsys):
    tree = staged
    tree.image.write_bytes(b"different synthetic installer")
    set_field(tree, "AppImage SHA-256", archive._digest(tree.image))
    invoke(monkeypatch, "candidate", "--check", "--appimage", tree.image)
    invoke(
        monkeypatch,
        "candidate",
        "--check",
        "--bundle",
        tree.bundle,
        "--appimage",
        tree.image,
        status=1,
    )
    assert "packaged AppImage" in capsys.readouterr().err


@pytest.mark.parametrize(
    "field",
    [
        "Sibling file list SHA-256",
        "Licence notices SHA-256",
        "Dependency inventory SHA-256",
        "Verification report SHA-256",
    ],
)
def test_check_rejects_digest_unbound_to_bundle(staged, monkeypatch, capsys, field):
    set_field(staged, field, "9" * 64)
    invoke(monkeypatch, "candidate", "--check", "--bundle", staged.bundle, status=1)
    assert "SHA-256" in capsys.readouterr().err


@pytest.mark.parametrize(
    "name",
    [
        release_desktop._PACKAGE,
        release_desktop._NOTICES,
        "appimage-inventory.json",
        "appimage-verification.json",
    ],
)
def test_check_hashes_packaged_member_bytes(staged, monkeypatch, capsys, name):
    member = staged.build / "desktop" / staged.image.parent.name / name
    member.write_bytes(b"x" * member.stat().st_size)
    repack(staged)
    refresh_bundle_record(staged)
    invoke(monkeypatch, "candidate", "--check", "--bundle", staged.bundle, status=1)
    assert f"/{name}: SHA-256 differs from the manifest" in capsys.readouterr().err


@pytest.mark.parametrize("same_size", [True, False])
def test_check_verifies_study_pdf_bytes_against_zip_manifest(
    staged, monkeypatch, capsys, same_size
):
    pdf = staged.build / "study/plan.pdf"
    pdf.write_bytes(b"x" * (pdf.stat().st_size + (0 if same_size else 1)))
    repack(staged)
    refresh_bundle_record(staged)
    invoke(
        monkeypatch,
        "candidate",
        "--check",
        "--bundle",
        staged.bundle,
        "--appimage",
        staged.image,
        status=1,
    )
    field = "SHA-256" if same_size else "size"
    assert f"study/plan.pdf: {field} differs from the manifest" in capsys.readouterr().err


@pytest.mark.parametrize(
    "field, value",
    [
        ("final", 1),
        ("commit", "b" * 40),
        ("exam_hashes", {"exam-1": "9" * 64}),
    ],
)
def test_check_validates_matching_manifest_metadata(staged, monkeypatch, capsys, field, value):
    manifest = staged.build / archive.MANIFEST
    data = json.loads(manifest.read_bytes())
    data[field] = value
    write_json(manifest, data)
    repack(staged)
    refresh_bundle_record(staged)
    set_field(staged, "Sibling file list SHA-256", archive._digest(manifest))
    invoke(monkeypatch, "candidate", "--check", "--bundle", staged.bundle, status=1)
    assert "manifest final flag, commit or exam hashes" in capsys.readouterr().err


def test_check_rejects_duplicate_manifest(staged, monkeypatch, capsys):
    with (
        zipfile.ZipFile(staged.bundle, "a") as bundle,
        pytest.warns(UserWarning, match="Duplicate"),
    ):
        bundle.write(staged.build / archive.MANIFEST, archive.MANIFEST)
    refresh_bundle_record(staged)
    invoke(monkeypatch, "candidate", "--check", "--bundle", staged.bundle, status=1)
    assert "duplicate ZIP member: MANIFEST.json" in capsys.readouterr().err


def test_check_rejects_bundle_from_before_substituted_records_commit(staged, monkeypatch, capsys):
    (staged.root / "reviews/later.md").touch()
    later = commit(staged.root, "Add records")
    set_field(staged, "Commit", later)
    invoke(monkeypatch, "candidate", "--check", "--bundle", staged.bundle, status=1)
    assert "manifest final flag, commit or exam hashes" in capsys.readouterr().err


def test_check_rejects_annotated_tag_object(staged, monkeypatch, capsys):
    tag = subprocess.check_output(
        ["git", "mktag"],
        cwd=staged.root,
        input=f"object {staged.head}\ntype commit\ntag synthetic\n"
        "tagger Synthetic <synthetic@example.invalid> 0 +0000\n\nA synthetic tag\n",
        text=True,
    ).strip()
    set_field(staged, "Commit", tag)
    invoke(monkeypatch, "candidate", "--check", status=1)
    assert "candidate SHA must name a Git commit" in capsys.readouterr().err


def set_field(tree, field, value):
    prefix = f"| {field} | "
    tree.record.write_text(
        "".join(
            f"{prefix}{value} |\n" if line.startswith(prefix) else line
            for line in tree.record.read_text().splitlines(keepends=True)
        )
    )


def refresh_bundle_record(tree):
    set_field(tree, "Bundle bytes", tree.bundle.stat().st_size)
    set_field(tree, "Bundle SHA-256", archive._digest(tree.bundle))


@pytest.mark.parametrize("mode", ["write", "check"])
@pytest.mark.parametrize(
    "job, images, command, error",
    [
        ("pdf", {}, None, "requires container image digests"),
        ("release", {}, None, "requires container image digests"),
        ("desktop-smoke", {}, None, "requires container image digests"),
        ("desktop-bundle", {}, None, "requires container image digests"),
        ("pdf", {"tex": "sha256:" + "c" * 64}, None, "must include the recorded TeX image"),
        (
            "app-e2e",
            {},
            "podman run browser-image pnpm exec playwright test",
            "requires container image digests",
        ),
        (
            "app-e2e",
            {},
            "printf preparing && /usr/bin/docker container run browser-image",
            "requires container image digests",
        ),
        *(
            ("app-e2e", {}, command, "requires container image digests")
            for command in (
                "podman --log-level=error run --rm browser pnpm test",
                "docker --context default run --rm browser pnpm test",
                "docker compose -f ci.yml run --rm browser pnpm test",
                "docker-compose -f ci.yml run --rm browser pnpm test",
                "sudo -E podman run browser pnpm test",
                "timeout 30s sh -c 'docker run --rm browser pnpm test'",
                "env CI=1 bash -c 'podman run --rm browser pnpm test'",
                "env -C ./docker docker run --rm browser pnpm test",
                "sh -c 'if docker run --rm browser pnpm test; then echo ok; else exit 1; fi'",
                "T=podman; $T run browser pnpm test",
                "echo `podman run browser pnpm test`",
                "podman-remote run browser pnpm test",
                "env -S 'CI=1\\_docker run --rm browser pnpm test'",
                "CI=1_podman run --rm browser pnpm test",
                "podman_ run --rm browser pnpm test",
                "\u00e9docker run --rm browser pnpm test",
                # Fail closed: naming a tool needs digests even when nothing launches.
                "docker --version && pnpm -C app test",
                "podman run --help && pnpm -C app test",
                "pnpm -C app test -- --filter docker run",
                "printf '%s\\n' '&& docker run sample'",
            )
        ),
    ],
)
def test_requires_matching_container_evidence(
    tree, monkeypatch, capsys, mode, job, images, command, error
):
    args = change_run(tree, monkeypatch, mode, job, images, command)
    invoke(monkeypatch, "candidate", *args, status=1)
    assert error in capsys.readouterr().err


@pytest.mark.parametrize("mode", ["write", "check"])
@pytest.mark.parametrize(
    "command",
    [
        "pnpm -C app test",
        "pnpm -C app test -- --filter dockerfile",
        "cat .github/pdf.Dockerfile && pnpm -C app test",
        "make -k check && uv run apcy guard",
    ],
)
def test_host_run_allows_commands_without_container_tools(tree, monkeypatch, mode, command):
    args = change_run(tree, monkeypatch, mode, "app", {}, command)
    invoke(monkeypatch, "candidate", *args)


def change_run(tree, monkeypatch, mode, job, images, command):
    if mode == "write":
        data = json.loads(tree.evidence.read_bytes())
        data["runs"][job]["images"] = images
        if command is not None:
            data["runs"][job]["command"] = command
        write_json(tree.evidence, data)
        args = tree.options
    else:
        invoke(monkeypatch, "candidate", *tree.options)
        prefix = f"| {release_candidate.RUNS[job]} | "
        lines = tree.record.read_text().splitlines(keepends=True)
        for index, line in enumerate(lines):
            if line.startswith(prefix):
                cells = line.split(" | ")
                if command is not None:
                    cells[1] = release_candidate._cell(command)
                cells[2] = json.dumps(images, sort_keys=True)
                lines[index] = " | ".join(cells)
                break
        tree.record.write_text("".join(lines))
        args = ("--check",)
    return args


@pytest.mark.parametrize("defect", ["tracker", "ledger", "evidence"])
def test_creation_requires_matching_inputs(tree, monkeypatch, capsys, defect):
    if defect == "tracker":
        monkeypatch.setenv(CANDIDATES, json.dumps({**tree.hashes, "exam-1": "9" * 64}))
        error = "tracker candidates"
    elif defect == "ledger":
        tree.rounds[0]["exams"][0]["exam_hash"] = "9" * 64
        write_json(tree.root / LEDGER, {"rounds": tree.rounds[:1]})
        head = commit(tree.root, "Latest ledger round is stale")
        assert head != tree.head
        error = "latest batch ledger round"
    else:
        evidence = json.loads(tree.evidence.read_bytes())
        del evidence["runs"]["desktop-bundle"]
        write_json(tree.evidence, evidence)
        error = "evidence runs"
    invoke(monkeypatch, "candidate", *tree.options, status=1)
    assert error in capsys.readouterr().err
    assert not tree.record.exists()


FORBIDDEN = [
    ("fixtures/example.json", b"fixture"),
    ("nested/fx-example.json", b"fixture"),
    ("notes/discovery/readme.txt", b"discovery"),
    ("notes/AUDITS/readme.txt", b"review"),
    ("nested/clones/example.txt", b"reference"),
    ("nested/bluebook-refs/sample.txt", b"reference"),
    ("nested/scratchpad/readme.txt", b"reference"),
    ("nested/reference.txt", b"reference"),
    ("practice-attempt-20261220-101500.json", b"attempt"),
    ("session-fixtures.ts", b"fixture"),
    ("requirements-fixture.yaml", b"fixture"),
    ("__fixtures__/sample.json", b"fixture"),
    ("attempts.json", b"attempt"),
    ("settings/.env.production", b"credential"),
    ("nested/.docker/config.json", b'{"auths":{"example.invalid":{"auth":"synthetic"}}}'),
    ("nested/.config/gh/hosts.yml", b"example.invalid:\n  oauth_token: synthetic\n"),
    ("notes.txt", b"ghp_" + b"Z" * 36),
]


@pytest.mark.parametrize("name, data", FORBIDDEN)
def test_candidate_tests_bundle_file_list(tree, monkeypatch, capsys, name, data):
    added = tree.build / name
    added.parent.mkdir(parents=True, exist_ok=True)
    added.write_bytes(data)
    repack(tree)
    invoke(monkeypatch, "candidate", *tree.options, status=1)
    error = (
        "credential"
        if name.endswith(("notes.txt", ".production", "config.json", "hosts.yml"))
        else "forbidden release name"
    )
    assert error in capsys.readouterr().err
    assert not tree.record.exists()


def test_file_list_keeps_current_study_pdfs_and_notices():
    study = archive.pdf.study.inventory(ROOT / "study")
    assert len(study) == 136
    for name in study:
        release_candidate_files.check_name(f"study/{name}.pdf")
    for name in (release_desktop._NOTICES, "NOTICE.md", "ALPINE-PACKAGES.tsv", "COPYING"):
        release_candidate_files.check_name(release_desktop._DOC + name)


@pytest.mark.skipif(
    not all(shutil.which(tool) for tool in ("node", "unsquashfs", "mksquashfs")),
    reason="synthetic AppImage inspection needs Node and SquashFS tools",
)
@pytest.mark.parametrize("extra", [None, *FORBIDDEN])
def test_candidate_lists_actual_appimage_payload(tmp_path, extra):
    payload = tmp_path / "payload"
    payload.mkdir()
    (payload / "AppRun").write_text("Never run this synthetic launcher.\n")
    if extra is not None:
        name, data = extra
        added = payload / name
        added.parent.mkdir(parents=True, exist_ok=True)
        added.write_bytes(data)
    squashfs = tmp_path / "payload.sqfs"
    subprocess.run(
        ["mksquashfs", payload, squashfs, "-noappend", "-processors", "1"],
        check=True,
        capture_output=True,
    )
    image = tmp_path / "Synthetic.AppImage"
    image.write_bytes(b"\x7fELF\x02\x01\x01\x00AI\x02" + squashfs.read_bytes())
    if extra is None:
        release_candidate_files.check_appimage_files(image)
    else:
        with pytest.raises(ValueError, match="forbidden release name|credential"):
            release_candidate_files.check_appimage_files(image)
