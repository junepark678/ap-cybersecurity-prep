"""Synthetic B0.7 outputs. No app builds, executable probes or policy exceptions."""

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
from apcy.release_desktop import _APK_LOCK, _DOC, _RUST_POLICY, desktop_files

COMMIT = "0123456789" * 4
LINUX = f"desktop-{COMMIT}-Linux-x86_64"
NOTICES = "THIRD-PARTY-LICENSES.txt"
IMAGE = "Practice_Exam-release-x86_64.AppImage"
ROOT = Path(__file__).resolve().parents[1]
PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c02"
    "0000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082"
)
INPUT_MANIFEST = hashlib.sha256(b"SHA256SUMS").hexdigest()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def record(path: Path) -> dict:
    return {"name": path.name, "sha256": digest(path.read_bytes())}


def write(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def checksums(folder: Path) -> None:
    sums = folder / "SHA256SUMS"
    rows = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path != sums:
            rows.append(f"{digest(path.read_bytes())}  {path.relative_to(folder).as_posix()}\n")
    sums.write_bytes("".join(rows).encode())


def write_build_evidence(folder: Path, bundle: Path):
    write(
        folder / "evidence/appimage-build.json",
        {
            "appimage": record(bundle)["sha256"],
            "apkLock": digest(_APK_LOCK.read_bytes()),
            "commit": COMMIT,
            "clean": True,
            "inputManifest": INPUT_MANIFEST,
            "runtime": "617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46",
        },
    )


def package(folder: Path, rust: bytes, expected: dict):
    """Produce distinct inventory and scan records from the same synthetic trees."""
    evidence = folder / "evidence"
    binary = b"synthetic ELF"
    native_path = "usr/bin/practice-exam"
    native = {"name": Path(native_path).name, "sha256": digest(binary)}
    notices = (folder / NOTICES).read_bytes()
    notice_path = "usr/lib/Practice Exam/"
    content = {native_path: binary, notice_path + NOTICES: notices, "AppRun": b"#!/bin/sh\n"}
    notice = "licenses/test/doc/LICENSE"
    locked_name, checksum = next(
        line.split() for line in _APK_LOCK.read_text().splitlines() if line.startswith("aom-libs=")
    )
    _, version = locked_name.split("=", 1)
    alpine = (
        "package\tversion\torigin\tlicense\taports_commit\turl\tfiles\tapk_checksum\n"
        f"aom-libs\t{version}\taom\tBSD-2-Clause\tcommit\thttps://example.invalid\t1\t{checksum}\n"
    ).encode()
    content.update(
        {
            _DOC + "ALPINE-PACKAGES.tsv": alpine,
            _DOC + notice: b"package notice",
            "usr/share/example": b"package data",
        }
    )
    (evidence / "alpine-packages.tsv").write_bytes(alpine)
    (evidence / "notice-files.tsv").write_text(f"{notice}\t{digest(b'package notice')}\n")
    (evidence / "file-owners.tsv").write_text(
        f"{native_path}\tbuilt\nAppRun\tbuilt\nusr/share/example\taom-libs\n"
    )
    bundle = folder / IMAGE
    bundle.write_bytes(b"\x7fELF\x02\x01\x01\x00AI\x02 synthetic image")
    (evidence / "appimage-driver.log").write_bytes(b"")
    (evidence / "appimage-window.png").write_bytes(PNG)
    write(evidence / "appimage-page.json", {**expected, "origin": "tauri://localhost"})
    write_build_evidence(folder, bundle)
    write(
        evidence / "matrix.json",
        {
            "appimage": {"file": IMAGE, "sha256": record(bundle)["sha256"]},
            "distro": "fedora45",
            "session": "x11",
            "passed": True,
            "checks": {
                name: {"pass": True}
                for name in (
                    "page: the packaged release catalogue and rendered content match",
                    "processes: program and both WebKit helpers run through the bundled loader",
                    "processes: no host library or executable code is mapped",
                    "close: exits 0",
                )
            },
        },
    )

    inputs = {
        "bundle": record(bundle),
        "native": native,
        "notices": digest(rust),
        "cargoLock": digest(b"lock"),
        "policy": digest(
            _RUST_POLICY.read_bytes()
            + _APK_LOCK.with_name("licence-policy.json").read_bytes()
            + _APK_LOCK.with_name("runtime-policy.json").read_bytes()
        ),
    }
    installed = {path: digest(data) for path, data in content.items()}
    files = installed.copy()
    trees = {"payload": files, "installed": installed}
    scan = {
        "kind": "appimage",
        "bundle": inputs["bundle"],
        "native": native,
        "installed": installed,
        "files": files,
        "differences": [],
    }
    owners = {native["sha256"]: "cargo:practice-exam@0.1.0"}
    launcher = inputs["bundle"]["sha256"]
    locations = {"native": native["sha256"], "launcher": launcher}
    owners[launcher] = "launcher:appimage"
    for root, tree in trees.items():
        locations.update({root + "/" + path: sha for path, sha in tree.items() if sha in owners})
    scan["binaries"] = {
        path: {"sha256": sha, "type": "ELF", "imports": []} for path, sha in locations.items()
    }

    shell = {"name": "practice-exam", "version": "0.1.0"}
    crate = {
        "name": "example",
        "version": "1",
        "id": "cargo:example@1",
        "expression": "MIT",
        "applied": ["MIT"],
        "approval": "synthetic example",
        "tier": "permissive",
        "reviewed": False,
        "notice": [{"file": "LICENSE", "sha256": digest(b"example text")}],
        "noticeSource": None,
        "source": {"registry": "example", "sha256": digest(b"crate")},
    }
    components = [
        {
            "id": owner.split(":")[1],
            "name": owner,
            "kind": owner.split(":")[0],
            "licence": "MIT",
            "applied": ["MIT"],
            "approval": "synthetic example",
            "source": None,
            "copyright": [
                {"root": "payload", "path": notice_path + NOTICES, "sha256": digest(notices)}
            ],
        }
        for owner in sorted(set(owners.values()))
        if not owner.startswith("cargo:")
    ]
    inventory = {
        "schema": 1,
        "generator": "native-inventory",
        "format": "appimage",
        "shell": shell,
        "targets": [{"target": "x86_64-alpine-linux-musl", "runtime": 1, "buildOnly": 0}],
        "runtime": sorted({*owners.values(), crate["id"]}),
        "binaries": owners,
        "crates": {"runtime": [crate], "buildOnly": [], "firstParty": [shell]},
        "components": components,
        "osProvided": [],
        "inputs": inputs,
        "differences": scan["differences"],
    }
    write(
        evidence / "rust-crates.json",
        {
            "schema": 1,
            "generator": "native-inventory-rust-notices",
            **{key: inventory[key] for key in ("shell", "crates", "targets")},
            "inputs": {
                "cargoLock": inputs["cargoLock"],
                "notices": inputs["notices"],
                "policy": digest(_RUST_POLICY.read_bytes()),
            },
        },
    )
    path = folder / "appimage-inventory.json"
    write(path, inventory)
    write(folder / "appimage-verification.json", {**scan, "inventory": record(path)})


def write_embedding(folder: Path, expected: dict, assets: dict):
    release = folder / "evidence/release-data.json"
    write(release, {"catalogue": expected["catalogue"], "expected": expected, "hashes": assets})
    scan = json.loads((folder / "appimage-verification.json").read_bytes())
    write(
        folder / "evidence/embedded-check.json",
        {"native": scan["native"]["sha256"], "releaseData": record(release)["sha256"]},
    )


@pytest.fixture
def desktop(tmp_path: Path) -> Path:
    root = tmp_path / "desktop"
    folder = root / LINUX
    (folder / "evidence").mkdir(parents=True)
    rust = b"RUST CRATES LINKED INTO THE DESKTOP SHELL\nexample 1\n"
    (folder / NOTICES).write_bytes(b"Third-party software in this program.\nweb\n" + rust)
    catalogue = {"schema_version": 1, "exams": []}
    expected = {
        "title": "Practice Exam",
        "catalogue": catalogue,
        "items": [],
        "alerts": 1,
        "lines": ["No exams installed"],
    }
    write(folder / "evidence/expected-page.json", expected)
    package(folder, rust, expected)
    assets = {"app.js": digest(rust), "exams/catalog.js": digest(b"catalogue")}
    write_embedding(folder, expected, assets)
    write(
        folder / "verification.json",
        {
            "commit": COMMIT,
            "targets": ["x86_64-alpine-linux-musl"],
            "formats": ["appimage"],
            "verified": ["appimage-verification.json"],
            "catalogue": catalogue,
            "embeddedAssets": assets,
            "inputManifest": INPUT_MANIFEST,
        },
    )
    checksums(folder)
    return root


def test_complete_read_only_desktop(desktop: Path):
    def snapshot():
        return {
            p: (p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
            for p in desktop.rglob("*")
        }

    before = snapshot()
    expected = sorted(p for p in before if p.is_file())
    assert len(expected) == 18
    assert desktop_files(desktop, COMMIT) == expected
    assert snapshot() == before


def test_populated_catalogue_and_launch_evidence(desktop: Path):
    folder = desktop / LINUX
    exam = {
        "id": "exam-2",
        "order": 0,
        "title": "Second",
        "question_count": 60,
        "hash": digest(b"exam"),
        "questions": "exams/exam-2.questions.js",
        "answers": "exams/exam-2.answers.js",
    }
    catalogue = {"schema_version": 1, "exams": [exam]}
    path = folder / "verification.json"
    data = json.loads(path.read_bytes())
    data["catalogue"] = catalogue
    for asset in (exam["questions"], exam["answers"], "exams/exam-2/figures/test.svg"):
        data["embeddedAssets"][asset] = digest(asset.encode())
    write(path, data)
    evidence = folder / "evidence"
    for page in (evidence / "expected-page.json", evidence / "appimage-page.json"):
        write(
            page,
            {
                **json.loads(page.read_bytes()),
                "catalogue": catalogue,
                "items": ["exam-2"],
                "alerts": 0,
                "lines": ["Choose"],
            },
        )
    write_embedding(
        folder, json.loads((evidence / "expected-page.json").read_bytes()), data["embeddedAssets"]
    )
    checksums(folder)
    assert evidence / "appimage-page.json" in desktop_files(desktop, COMMIT)


@pytest.mark.parametrize(
    ("programs", "lacking"),
    [
        (None, None),
        ({"sat-rw"}, None),
        (None, "trainer/packs/bc-u3-chain.js"),
        ({"sat-rw"}, "trainer/packs/sat-rw-s-01.js"),
        (None, "licences/texts.js"),
        (set(), None),
    ],
)
def test_embedded_trainer_bank_has_whole_programs(desktop: Path, programs, lacking):
    folder = desktop / LINUX
    path = folder / "verification.json"
    data = json.loads(path.read_bytes())
    skills = json.loads((ROOT / "trainer/skills.json").read_bytes())["skills"]
    names = {
        f"trainer/packs/{skill['id']}.js"
        for skill in skills
        if programs is None or skill["program"] in programs
    }
    names |= {"trainer/index.js", "trainer/figures/cy-3-4/network.svg"}
    names |= {"licences/index.js", "licences/texts.js"}
    for name in names - {lacking}:
        data["embeddedAssets"][name] = digest(name.encode())
    write(path, data)
    expected = json.loads((folder / "evidence/expected-page.json").read_bytes())
    write_embedding(folder, expected, data["embeddedAssets"])
    checksums(folder)
    if lacking or programs == set():
        with pytest.raises(ValueError, match="Trainer bank|complete catalogue inventory"):
            desktop_files(desktop, COMMIT)
    else:
        assert desktop_files(desktop, COMMIT)


def test_mixed_versioned_catalogue_and_program_capture(desktop: Path):
    folder = desktop / LINUX
    plan = {
        "id": "calculus-bc/may-2027/bc-1",
        "title": "BC form 1",
        "directory": "exams/bc-1",
        "hash": digest(b"form"),
        "manifestHash": digest(b"manifest"),
        "profile": "calculus-bc/1",
        "sections": 4,
        "program_title": "Calculus BC",
        "edition_title": "May 2027",
        "number": 1,
    }
    assets = {
        "app.js": digest(b"app"),
        "exams/catalog.js": digest(b"catalog"),
        "exams/exam-1.questions.js": digest(b"questions"),
        "exams/exam-1.answers.js": digest(b"answers"),
    }
    for kind in ("questions", "answers"):
        for part in ("mcq-a", "mcq-b", "frq-a", "frq-b"):
            assets[f"exams/bc-1/{kind}/{part}.js"] = digest(f"{kind}/{part}".encode())
    assets.update(
        {
            "exams/bc-1/plan.js": digest(b"plan"),
            "exams/bc-1/figures/bc-1-mcq-a-q01.svg": digest(b"figure"),
        }
    )
    catalog = json.loads((folder / "verification.json").read_bytes())["catalogue"]
    catalogue_exam = catalog["exams"]
    catalogue_exam.append(
        {
            "id": "exam-1",
            "title": "Practice Exam 1",
            "order": 0,
            "question_count": 60,
            "hash": digest(b"exam"),
            "questions": "exams/exam-1.questions.js",
            "answers": "exams/exam-1.answers.js",
        }
    )
    catalogue = {"schema_version": 1, "exams": catalogue_exam}
    program_cards = {
        "cyber": [
            {
                "id": "exam-1",
                "title": "Practice Exam 1",
                "meta": "60 multiple-choice questions and a written section",
                "status": "Not started",
            }
        ],
        "calculus-bc": [
            {
                "id": plan["id"],
                "title": "Practice Exam 1",
                "meta": "Versioned form in 4 sections",
                "status": "Not started",
            }
        ],
    }
    expected = {
        "title": "Practice Exam",
        "catalogue": catalogue,
        "planCatalogue": [plan],
        "items": ["exam-1"],
        "lines": ["Practice Exam", "Program", "Cybersecurity", "Calculus BC"],
        "alerts": 0,
        "programs": [
            {"id": "cyber", "title": "Cybersecurity", "checked": True},
            {"id": "calculus-bc", "title": "Calculus BC", "checked": False},
        ],
        "activeProgram": "cyber",
        "visibleCards": program_cards["cyber"],
        "programCards": program_cards,
    }
    summary_path = folder / "verification.json"
    summary = json.loads(summary_path.read_bytes())
    summary["catalogue"] = catalogue
    summary["embeddedAssets"] = assets
    write(summary_path, summary)
    for page in (folder / "evidence/expected-page.json", folder / "evidence/appimage-page.json"):
        if page.name == "expected-page.json":
            write(page, expected)
        else:
            write(
                page,
                {
                    **{key: value for key, value in expected.items() if key != "programCards"},
                    "origin": "tauri://localhost",
                },
            )
    write(
        folder / "evidence/release-data.json",
        {"catalogue": catalogue, "planCatalogue": [plan], "expected": expected, "hashes": assets},
    )
    scan = json.loads((folder / "appimage-verification.json").read_bytes())
    write(
        folder / "evidence/embedded-check.json",
        {
            "native": scan["native"]["sha256"],
            "releaseData": record(folder / "evidence/release-data.json")["sha256"],
        },
    )
    checksums(folder)
    assert folder / "evidence/release-data.json" in desktop_files(desktop, COMMIT)


@pytest.mark.parametrize(
    "damage",
    [
        "missing-module",
        "missing-frq-b",
        "invalid-route-key",
        "bc-route-key",
        "extra-module",
        "selected-card",
        "card-metadata",
        "swapped-cards",
        "duplicate-card",
        "unchecked-program",
        "dev-profile",
    ],
)
def test_rejects_malformed_mixed_catalogue(desktop: Path, damage: str):
    # Reuse the complete mixed fixture and alter one captured invariant.
    test_mixed_versioned_catalogue_and_program_capture(desktop)
    folder = desktop / LINUX
    release = json.loads((folder / "evidence/release-data.json").read_bytes())
    if damage == "missing-module":
        del release["hashes"]["exams/bc-1/questions/mcq-a.js"]
    elif damage == "missing-frq-b":
        del release["hashes"]["exams/bc-1/answers/frq-b.js"]
    elif damage == "invalid-route-key":
        release["hashes"]["exams/bc-1/route-keys/../route.js"] = digest(b"route")
    elif damage == "bc-route-key":
        release["hashes"]["exams/bc-1/route-keys/m1.js"] = digest(b"route")
    elif damage == "extra-module":
        release["hashes"]["exams/bc-1/questions/extra.js"] = digest(b"extra")
    elif damage == "swapped-cards":
        (
            release["expected"]["programCards"]["cyber"],
            release["expected"]["programCards"]["calculus-bc"],
        ) = (
            release["expected"]["programCards"]["calculus-bc"],
            release["expected"]["programCards"]["cyber"],
        )
    elif damage == "duplicate-card":
        release["expected"]["programCards"]["calculus-bc"].append(
            release["expected"]["programCards"]["calculus-bc"][0]
        )
    elif damage == "unchecked-program":
        release["expected"]["programs"][0]["checked"] = False
    elif damage == "dev-profile":
        release["planCatalogue"][0]["profile"] = "fixture-paper/1"
    elif damage == "selected-card":
        release["expected"]["visibleCards"] = []
    elif damage == "card-metadata":
        release["expected"]["programCards"]["calculus-bc"][0]["meta"] = "Wrong metadata"
    if damage in {
        "selected-card",
        "card-metadata",
        "swapped-cards",
        "duplicate-card",
        "unchecked-program",
        "dev-profile",
    }:
        write(folder / "evidence/expected-page.json", release["expected"])
        write(
            folder / "evidence/appimage-page.json",
            {
                **{
                    key: value
                    for key, value in release["expected"].items()
                    if key != "programCards"
                },
                "origin": "tauri://localhost",
            },
        )
    write(folder / "evidence/release-data.json", release)
    summary_path = folder / "verification.json"
    summary = json.loads(summary_path.read_bytes())
    summary["embeddedAssets"] = release["hashes"]
    write(summary_path, summary)
    scan = json.loads((folder / "appimage-verification.json").read_bytes())
    write(
        folder / "evidence/embedded-check.json",
        {
            "native": scan["native"]["sha256"],
            "releaseData": record(folder / "evidence/release-data.json")["sha256"],
        },
    )
    checksums(folder)
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("missing_routes", [False, True])
def test_sat_profile_requires_exact_modules_and_route_keys(desktop: Path, missing_routes: bool):
    test_mixed_versioned_catalogue_and_program_capture(desktop)
    folder = desktop / LINUX
    evidence = folder / "evidence"
    release = json.loads((evidence / "release-data.json").read_bytes())
    plan = release["planCatalogue"][0]
    old_dir = plan["directory"]
    plan.update(
        id="sat/1/sat-1",
        directory="exams/sat-1",
        profile="sat/1",
        title="SAT form 1",
        program_title="Reading, Writing and Math",
    )
    assets = {
        name: value
        for name, value in release["hashes"].items()
        if not name.startswith(old_dir + "/")
    }
    for kind in ("questions", "answers"):
        for module in ("r1", "r2-lower", "r2-upper", "m1", "m2-lower", "m2-upper"):
            assets[f"exams/sat-1/{kind}/{module}.js"] = digest(f"{kind}/{module}".encode())
    assets["exams/sat-1/plan.js"] = digest(b"sat plan")
    if not missing_routes:
        for module in ("m1", "r1"):
            assets[f"exams/sat-1/route-keys/{module}.js"] = digest(module.encode())
    release["hashes"] = assets
    expected = release["expected"]
    expected["planCatalogue"] = release["planCatalogue"]
    expected["programs"][1] = {"id": "sat", "title": "Reading, Writing and Math", "checked": False}
    expected["programCards"].pop("calculus-bc")
    expected["programCards"]["sat"] = [
        {
            "id": plan["id"],
            "title": "Practice Exam 1",
            "meta": "Versioned form in 4 sections",
            "status": "Not started",
        }
    ]
    summary_path = folder / "verification.json"
    summary = json.loads(summary_path.read_bytes())
    summary["embeddedAssets"] = assets
    write(summary_path, summary)
    write(evidence / "expected-page.json", expected)
    write(
        evidence / "appimage-page.json",
        {
            **{k: v for k, v in expected.items() if k != "programCards"},
            "origin": "tauri://localhost",
        },
    )
    write(evidence / "release-data.json", release)
    scan = json.loads((folder / "appimage-verification.json").read_bytes())
    write(
        evidence / "embedded-check.json",
        {
            "native": scan["native"]["sha256"],
            "releaseData": record(evidence / "release-data.json")["sha256"],
        },
    )
    checksums(folder)
    if missing_routes:
        with pytest.raises(ValueError):
            desktop_files(desktop, COMMIT)
    else:
        assert evidence / "release-data.json" in desktop_files(desktop, COMMIT)


def test_rejects_other_artifact_directory(desktop: Path):
    (desktop / f"desktop-{COMMIT}-Windows-x86_64").mkdir()
    with pytest.raises(ValueError, match="unexpected"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("commit", ["a" * 40, COMMIT[:7], "../" + COMMIT, "", COMMIT + "\n"])
def test_wrong_commit(desktop: Path, commit: str):
    with pytest.raises(ValueError):
        desktop_files(desktop, commit)


@pytest.mark.parametrize(
    "path",
    [
        f"{LINUX}/{IMAGE}",
        f"{LINUX}/{NOTICES}",
        f"{LINUX}/SHA256SUMS",
    ],
)
def test_missing_file(desktop: Path, path: str):
    member = desktop / path
    member.unlink()
    if member.name != "SHA256SUMS":
        checksums(desktop / path.split("/")[0])
    with pytest.raises(ValueError, match="missing"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize(
    "path",
    [
        "extra.txt",
        f"{LINUX}/evidence/.hidden",
        f"{LINUX}/evidence/deb-unverified.json",
        f"{LINUX}/practice-exam_0.1.0_amd64.deb",
    ],
)
def test_even_checksummed_extras_fail(desktop: Path, path: str):
    (desktop / path).write_bytes(b"{}")
    if "/" in path:
        checksums(desktop / path.split("/")[0])
    with pytest.raises(ValueError, match="unexpected"):
        desktop_files(desktop, COMMIT)


def test_diagnostic_directory_cannot_replace_artifact(desktop: Path):
    (desktop / LINUX).rename(desktop / LINUX.replace("desktop-", "desktop-diagnostics-"))
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("relative", ["", LINUX, f"{LINUX}/evidence", f"{LINUX}/{IMAGE}"])
def test_links_to_valid_input_rejected(desktop: Path, relative: str):
    path = desktop / relative
    external = path.rename(desktop.parent / "other")
    path.symlink_to(external, target_is_directory=external.is_dir())
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="needs a FIFO")
def test_reject_special_file_before_read(desktop: Path):
    path = desktop / LINUX / "evidence/appimage-driver.log"
    path.unlink()
    os.mkfifo(path)
    with pytest.raises(ValueError, match="regular file"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("bad", ["duplicate", "traversal", "omission", "tamper"])
def test_checksum_is_complete_and_exact(desktop: Path, bad: str):
    folder = desktop / LINUX
    sums = folder / "SHA256SUMS"
    data = sums.read_bytes()
    if bad == "duplicate":
        sums.write_bytes(data + data)
    elif bad == "traversal":
        sums.write_bytes(data.replace(b"  evidence/", b"  ../evidence/"))
    elif bad == "omission":
        sums.write_bytes(data.split(b"\n", 1)[1])
    else:
        (folder / "evidence/appimage-driver.log").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="SHA256SUMS"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize(
    "name", [IMAGE, NOTICES, "appimage-inventory.json", "appimage-verification.json"]
)
def test_rehashed_tampering(desktop: Path, name: str):
    folder = desktop / LINUX
    path = folder / name
    if name == "appimage-verification.json":
        scan = json.loads(path.read_bytes())
        scan["bundle"]["name"] = "other.AppImage"
        write(path, scan)
    else:
        path.write_bytes(path.read_bytes() + (b"!" if name == IMAGE else b" "))
    if name == IMAGE:
        write_build_evidence(folder, path)
        matrix = folder / "evidence/matrix.json"
        data = json.loads(matrix.read_bytes())
        data["appimage"]["sha256"] = record(path)["sha256"]
        write(matrix, data)
    checksums(folder)
    with pytest.raises(ValueError, match="inputs"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("defect", ["close", "verdict", "mandatory", "error"])
def test_rejects_failed_fedora_evidence(desktop: Path, defect: str):
    folder = desktop / LINUX
    path = folder / "evidence/matrix.json"
    matrix = json.loads(path.read_bytes())
    if defect == "close":
        matrix["checks"]["close: exits 0"] = {"pass": False, "detail": {"code": 1}}
    elif defect == "verdict":
        matrix["passed"] = False
    elif defect == "mandatory":
        del matrix["checks"]["page: the packaged release catalogue and rendered content match"]
    else:
        matrix["error"] = "probe failed"
    write(path, matrix)
    checksums(folder)
    with pytest.raises(ValueError, match="wrong AppImage matrix evidence"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize(
    ("filename", "key", "field", "message"),
    [
        ("verification.json", "embeddedAssets", "app.js", "embedded asset summary"),
        ("evidence/rust-crates.json", "inputs", "policy", "locked Rust inventory differs"),
        (
            "evidence/appimage-build.json",
            None,
            "inputManifest",
            "wrong Alpine AppImage build evidence",
        ),
        ("evidence/embedded-check.json", None, "native", "embedding report"),
        ("evidence/embedded-check.json", None, "releaseData", "embedding report"),
    ],
)
def test_rejects_rehashed_digest(desktop: Path, filename: str, key, field: str, message: str):
    folder = desktop / LINUX
    path = folder / filename
    data = json.loads(path.read_bytes())
    parent = data[key] if key else data
    parent[field] = "0" * 64
    write(path, data)
    checksums(folder)
    with pytest.raises(ValueError, match=message):
        desktop_files(desktop, COMMIT)


def test_reject_inspection_renamed_as_verification(desktop: Path):
    folder = desktop / LINUX
    path = folder / "appimage-verification.json"
    inspection = json.loads(path.read_bytes())
    del inspection["inventory"], inspection["differences"]
    inspection["payload"] = inspection["files"]
    write(path, inspection)
    checksums(folder)
    with pytest.raises(ValueError, match="unverified"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("broken", [b'{"commit":"a","commit":"b"}', b"NaN", b"{", b"[]", b"\xff"])
def test_strict_json(desktop: Path, broken: bytes):
    folder = desktop / LINUX
    (folder / "verification.json").write_bytes(broken)
    checksums(folder)
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize(
    ("os_name", "name", "keys", "replacement"),
    [
        (LINUX, "verification", "formats", ["appimage", "deb"]),
        (LINUX, "verification", "targets", ["x86_64-alpine-linux-musl", "x86_64-pc-windows-msvc"]),
        (LINUX, "verification", "verified", ["appimage-verification.json"] * 2),
        (LINUX, "verification", "catalogue/exams", [{"id": "fx-mini"}]),
        (LINUX, "evidence/appimage-page", "origin", "https://tauri.localhost"),
        (LINUX, "appimage-verification", "binaries/launcher/sha256", "b" * 64),
        (LINUX, "verification", "commit", "a" * 40),
        (LINUX, "appimage-verification", "control", {}),
        (LINUX, "appimage-verification", "binaries/native/type", "PE"),
        (LINUX, "appimage-verification", "binaries/native/imports", ["libpython3.so"]),
        (LINUX, "appimage-verification", "installed/extra", "a" * 64),
        (
            LINUX,
            "appimage-verification",
            "binaries/payload~1usr~1bin~1practice-exam/sha256",
            "a" * 64,
        ),
        (LINUX, "appimage-inventory", "osProvided", [{"name": "python3", "formats": ["deb"]}]),
        (LINUX, "appimage-verification", "native/sha256", "a" * 64),
        (LINUX, "appimage-inventory", "generator", "native-inventory-rust-notices"),
        (LINUX, "appimage-inventory", "inputs/policy", None),
        (LINUX, "appimage-inventory", "inputs/notices", "a" * 64),
        (LINUX, "appimage-inventory", "components/0/approval", None),
        (LINUX, "appimage-inventory", "crates/runtime/0/approval", "pending"),
        (LINUX, "appimage-inventory", "crates/runtime/0/notice", []),
        (LINUX, "appimage-inventory", "binaries", {}),
        (LINUX, "appimage-inventory", "runtime", ["cargo:practice-exam@0.1.0"]),
        (LINUX, "appimage-verification", "differences", {}),
        (LINUX, "evidence/appimage-build", "appimage", "0" * 64),
    ],
)
def test_inconsistent_records(desktop: Path, os_name: str, name: str, keys: str, replacement):
    folder = desktop / os_name
    path = folder / f"{name}.json"
    data = json.loads(path.read_bytes())
    *parts, key = [part.replace("~1", "/") for part in keys.split("/")]
    parent = data
    for part in parts:
        parent = parent[int(part) if isinstance(parent, list) else part]
    parent[key] = replacement
    write(path, data)
    if name.endswith("-inventory"):
        report = folder / name.replace("-inventory", "-verification.json")
        write(report, {**json.loads(report.read_bytes()), "inventory": record(path)})
    checksums(folder)
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


def test_package_signature(desktop: Path):
    folder = desktop / LINUX
    path = folder / IMAGE
    path.write_bytes(b"these bytes are not an AppImage")
    write_build_evidence(folder, path)
    checksums(folder)
    with pytest.raises(ValueError, match="signature"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("extra", ["../outside", "other.pyc", "pkg/libpython.so", "unexpected.dll"])
def test_unaccounted_payload_even_if_installed(desktop: Path, extra: str):
    folder = desktop / LINUX
    path = folder / "appimage-verification.json"
    scan = json.loads(path.read_bytes())
    scan["files"][extra] = scan["installed"][extra] = digest(b"extra")
    write(path, scan)
    checksums(folder)
    with pytest.raises(ValueError, match="invalid tree entry|unaccounted binary"):
        desktop_files(desktop, COMMIT)


def test_combined_notice_checked_independently_of_rust_suffix(desktop: Path):
    folder = desktop / LINUX
    path = folder / NOTICES
    path.write_bytes(path.read_bytes().replace(b"web", b"different web text"))
    checksums(folder)
    with pytest.raises(ValueError, match="packaged notices"):
        desktop_files(desktop, COMMIT)


def test_intake_of_real_alpine_appimage(tmp_path):
    if "APCY_DESKTOP_TEST_CACHE" not in os.environ:
        pytest.skip("set APCY_DESKTOP_TEST_CACHE to the cache from a real desktop build and matrix")
    repo = _APK_LOCK.parents[3]
    root = tmp_path / "desktop"
    subprocess.run(
        ["bash", "tools/desktop-linux.sh", "evidence", str(root)],
        cwd=repo,
        env={**os.environ, "APCY_DESKTOP_CACHE": os.environ["APCY_DESKTOP_TEST_CACHE"]},
        check=True,
    )
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    paths = desktop_files(root, commit)
    assert len(paths) == 18
    bundle = next(path for path in paths if path.name == IMAGE)
    assert 80_000_000 < bundle.stat().st_size < 95_000_000  # without a Mesa driver and Flite
    inventory = json.loads(bundle.with_name("appimage-inventory.json").read_bytes())
    assert len(inventory["binaries"]) >= 150
    assert any("webkit2gtk" in owner for owner in inventory["binaries"].values())


def test_notice_gate_on_real_alpine_appdir(tmp_path):
    if "APCY_DESKTOP_TEST_CACHE" not in os.environ:
        pytest.skip("set APCY_DESKTOP_TEST_CACHE to the cache from a real desktop build")
    cache = Path(os.environ["APCY_DESKTOP_TEST_CACHE"])
    work = cache / "out/work-release"
    doc = tmp_path / "AppDir" / _DOC
    shutil.copytree(work / "AppDir" / _DOC, doc)
    gate = _APK_LOCK.with_name("licence-policy.mjs")
    command = [
        os.environ.get("NODE_BIN", "node"),
        gate,
        work / "report",
        doc,
        cache / "web/dist-release/THIRD-PARTY-LICENSES.txt",
        cache / "out/rust-notices.txt",
        cache / "src/NOTICE.md",
        _APK_LOCK,
    ]
    subprocess.run(command, check=True, capture_output=True)
    package_notice = next(
        line.split("\t")[0]
        for line in (work / "report/notice-files.tsv").read_text().splitlines()
        if line.startswith("licenses/aom-libs/") and "/LICENSE\t" in line
    )
    runtime = json.loads(_APK_LOCK.with_name("runtime-policy.json").read_bytes())
    runtime_notices = [
        f"appimage-runtime/{notice['file']}"
        for component in runtime["components"]
        for notice in component["notices"]
    ]
    for name in (
        package_notice,
        "ALPINE-PACKAGES.tsv",
        "THIRD-PARTY-LICENSES.txt",
        "spdx/BSD-3-Clause.txt",
        "appimage-runtime/ATTRIBUTION.txt",
        *runtime_notices,
    ):
        path = doc / name
        original = path.rename(path.with_name("test-backup"))
        result = subprocess.run(command, capture_output=True, text=True)
        original.rename(path)
        assert result.returncode != 0 and name in result.stderr
    path = doc / runtime_notices[0]
    original = path.read_bytes()
    path.write_bytes(original + b"\n")
    result = subprocess.run(command, capture_output=True, text=True)
    path.write_bytes(original)
    assert result.returncode != 0 and "outer runtime notice changed" in result.stderr
    opaque = tmp_path / "AppDir/unreviewed-resource"
    opaque.write_bytes(b"\xff\x00\xff")
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode != 0 and "unknown opaque sidecar: unreviewed-resource" in result.stderr
