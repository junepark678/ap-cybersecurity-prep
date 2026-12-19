"""Synthetic B0.7 outputs. No app builds, executable probes or policy exceptions."""

import hashlib
import json
import os
import zipfile
from pathlib import Path

import pytest
from apcy.release_desktop import desktop_files

COMMIT = "0123456789" * 4
LINUX = f"desktop-{COMMIT}-Linux-x86_64"
MAC = f"desktop-{COMMIT}-macOS-universal"
WINDOWS = f"desktop-{COMMIT}-Windows-x86_64"
NOTICES = "THIRD-PARTY-LICENSES.txt"
DEB = "Practice Exam_0.1.0_amd64.deb"
IMAGE = "Practice Exam_0.1.0_amd64.AppImage"
DMG = "Practice Exam_0.1.0_universal.dmg"
ZIP = "Practice Exam.app.zip"
NSIS = "Practice Exam_0.1.0_x64-setup.exe"
PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c02"
    "0000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082"
)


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


def package(folder: Path, kind: str, name: str, targets: list, rust: bytes, expected: dict):
    """Produce distinct inventory and scan records from the same synthetic trees."""
    evidence = folder / "evidence"
    mac = kind in {"dmg", "zip"}
    windows = kind == "nsis"
    binary_type = "Mach-O" if mac else "PE" if windows else "ELF"
    binary = b"synthetic native for " + binary_type.encode()
    native_path = "Contents/MacOS/practice-exam" if mac else "usr/bin/practice-exam"
    if windows:
        native_path = "practice-exam.exe"
    native = {"name": Path(native_path).name, "sha256": digest(binary)}
    notices = (folder / NOTICES).read_bytes()
    notice_path = "Contents/Resources/" if mac else "" if windows else "usr/lib/Practice Exam/"
    content = {native_path: binary, notice_path + NOTICES: notices}
    bundle = folder / name
    if mac:
        content["Contents/Info.plist"] = b"<plist/>"
        if kind == "dmg":
            bundle.write_bytes(b"synthetic image" + b"koly" + bytes(508))
        else:
            with zipfile.ZipFile(bundle, "w") as archive:
                for key, value in content.items():
                    archive.writestr("Practice Exam.app/" + key, value)
        for phase in ("launch", "blank", "relaunch"):
            (evidence / f"{kind}-{phase}.png").write_bytes(PNG)
            text = b"" if phase == "blank" else b"Practice Exam"
            (evidence / f"{kind}-{phase}.txt").write_bytes(text)
            if phase != "blank":
                (evidence / f"{kind}-{phase}-ax.txt").write_bytes(text)
                (evidence / f"{kind}-{phase}-window.txt").write_text(
                    f"{phase} Practice Exam, pid 100, synthetic window"
                )
    else:
        (evidence / f"{kind}-driver.log").write_bytes(b"")
        (evidence / f"{kind}-window.png").write_bytes(PNG)
        origin = "https://tauri.localhost" if windows else "tauri://localhost"
        write(evidence / f"{kind}-page.json", {**expected, "origin": origin})
        if windows:
            bundle.write_bytes(b"MZ synthetic \xef\xbe\xad\xdeNullsoftInst")
            content["uninstall.exe"] = b"mock uninstaller"
            write(
                evidence / "nsis-session.json",
                {
                    "application": "practice-exam.exe",
                    "errors": [],
                    "phases": [
                        {"name": phase}
                        for phase in (
                            "preflight",
                            "driver",
                            "launch",
                            "listener",
                            "ownership",
                            "webview",
                            "session",
                            "window",
                            "teardown",
                        )
                    ],
                },
            )
        elif kind == "appimage":
            bundle.write_bytes(b"\x7fELF\x02\x01\x01\x00AI\x02 synthetic image")
            content["AppRun"] = b"#!/bin/sh\n"
            write(evidence / "appimage-provenance.json", {"output": record(bundle)["sha256"]})
            (evidence / "bundler-tools.sha256").write_bytes(
                (digest(b"tool") + "  linuxdeploy-plugin-appimage-x86_64.AppImage\n").encode()
            )
        else:
            bundle.write_bytes(b"!<arch>\ndebian-binary synthetic deb")
            content["usr/lib/Practice Exam/plugin.so"] = b"mock plugin"

    inputs = {
        "bundle": record(bundle),
        "native": native,
        "notices": digest(rust),
        "cargoLock": digest(b"lock"),
        "policy": digest(b"policy"),
    }
    installed = {path: digest(data) for path, data in content.items()}
    prefix = "Practice Exam.app/" if mac else ""
    files = {prefix + path: sha for path, sha in installed.items()}
    trees = {"payload": files, "installed": installed}
    scan = {
        "kind": kind,
        "bundle": inputs["bundle"],
        "native": native,
        "installed": installed,
        "files": files,
        "differences": [],
    }
    owners = {native["sha256"]: "cargo:practice-exam@0.1.0"}
    if kind == "dmg":
        files["Applications"] = "link:" + digest(b"/Applications")
    if kind == "deb":
        scan["control"] = {"control": digest(b"Package: practice-exam")}
        owners[digest(b"mock plugin")] = "library:plugin"
    if windows:
        scan["nsis"] = {"name": "installer.nsi", "sha256": digest(b"script")}
        nested = {"$PLUGINSDIR/System.dll": digest(b"inner")}
        inputs["uninstaller"] = {
            "name": "uninstall.exe",
            "sha256": installed["uninstall.exe"],
            "files": nested,
        }
        trees.update({"payload/uninstall.exe!": nested, "installed/uninstall.exe!": nested})
        temporary = "$TEMP/MicrosoftEdgeWebview2Setup.exe"
        files[temporary] = digest(b"temp")
        scan["differences"].append(
            {
                "path": temporary,
                "extracted": files[temporary],
                "installed": None,
                "reason": "used at install time",
            }
        )
        for component in [digest(b"inner"), digest(b"temp"), installed["uninstall.exe"]]:
            owners[component] = "installer:test"
    locations = {"native": native["sha256"]}
    if kind in {"appimage", "nsis"}:
        locations["launcher"] = inputs["bundle"]["sha256"]
        owners[locations["launcher"]] = "launcher:" + kind
    for root, tree in trees.items():
        locations.update({root + "/" + path: sha for path, sha in tree.items() if sha in owners})
    scan["binaries"] = {
        path: {"sha256": sha, "type": binary_type, "imports": []} for path, sha in locations.items()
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
        "format": kind,
        "shell": shell,
        "targets": [{"target": target, "runtime": 1, "buildOnly": 0} for target in targets],
        "runtime": sorted({*owners.values(), crate["id"]}),
        "binaries": owners,
        "crates": {"runtime": [crate], "buildOnly": [], "firstParty": [shell]},
        "components": components,
        "osProvided": [],
        "inputs": inputs,
        "differences": scan["differences"],
    }
    path = folder / f"{kind}-inventory.json"
    write(path, inventory)
    write(folder / f"{kind}-verification.json", {**scan, "inventory": record(path)})


@pytest.fixture
def desktop(tmp_path: Path) -> Path:
    root = tmp_path / "desktop"
    for suffix, targets, formats in (
        (LINUX, ["x86_64-unknown-linux-gnu"], {"deb": DEB, "appimage": IMAGE}),
        (MAC, ["aarch64-apple-darwin", "x86_64-apple-darwin"], {"dmg": DMG, "zip": ZIP}),
        (WINDOWS, ["x86_64-pc-windows-msvc"], {"nsis": NSIS}),
    ):
        folder = root / suffix
        (folder / "evidence").mkdir(parents=True)
        rust = b"RUST CRATES LINKED INTO THE DESKTOP SHELL\nexample 1\n" + suffix.encode() + b"\n"
        (folder / NOTICES).write_bytes(b"Third-party software included in app.js.\nweb\n" + rust)
        catalogue = {"schema_version": 1, "exams": []}
        expected = {
            "title": "Practice Exam",
            "catalogue": catalogue,
            "items": [],
            "alerts": 1,
            "lines": ["No exams installed"],
        }
        write(folder / "evidence/expected-page.json", expected)
        for kind, name in formats.items():
            package(folder, kind, name, targets, rust, expected)
        write(
            folder / "verification.json",
            {
                "commit": COMMIT,
                "targets": targets,
                "formats": list(formats),
                "verified": [f"{kind}-verification.json" for kind in formats],
                "catalogue": catalogue,
                "embeddedAssets": {
                    "app.js": digest(rust),
                    "exams/catalog.js": digest(b"catalogue"),
                },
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
    assert len(expected) == 59
    assert desktop_files(desktop, COMMIT) == expected
    assert snapshot() == before


def test_populated_catalogue_and_zoom_evidence(desktop: Path):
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
    for folder in desktop.iterdir():
        path = folder / "verification.json"
        data = json.loads(path.read_bytes())
        data["catalogue"] = catalogue
        for asset in (exam["questions"], exam["answers"], "exams/exam-2/figures/test.svg"):
            data["embeddedAssets"][asset] = digest(asset.encode())
        write(path, data)
        for page in (folder / "evidence").glob("*-page.json"):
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
        if folder.name == MAC:
            (folder / "evidence/dmg-launch-zoom-1.png").write_bytes(PNG)
            (folder / "evidence/dmg-launch-zoom-1.txt").write_bytes(b"Choose")
        checksums(folder)
    assert desktop / MAC / "evidence/dmg-launch-zoom-1.png" in desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("commit", ["a" * 40, COMMIT[:7], "../" + COMMIT, "", COMMIT + "\n"])
def test_wrong_commit(desktop: Path, commit: str):
    with pytest.raises(ValueError):
        desktop_files(desktop, commit)


@pytest.mark.parametrize(
    "path",
    [
        f"{LINUX}/{DEB}",
        f"{LINUX}/{IMAGE}",
        f"{MAC}/{ZIP}",
        f"{MAC}/{DMG}",
        f"{WINDOWS}/{NSIS}",
        f"{MAC}/verification.json",
        f"{WINDOWS}/nsis-inventory.json",
        f"{LINUX}/{NOTICES}",
        f"{MAC}/zip-verification.json",
        f"{WINDOWS}/evidence/nsis-driver.log",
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
        f"{MAC}/Other.app.zip",
        f"{LINUX}/evidence/.hidden",
        f"{WINDOWS}/evidence/nsis-components-unverified.json",
        f"{LINUX}/evidence/deb-unverified.json",
        f"{MAC}/evidence/zip-launch-zoom-2.png",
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
    (desktop / WINDOWS).rename(desktop / WINDOWS.replace("desktop-", "desktop-diagnostics-"))
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("relative", ["", LINUX, f"{MAC}/evidence", f"{WINDOWS}/{NSIS}"])
def test_links_to_valid_input_rejected(desktop: Path, relative: str):
    path = desktop / relative
    external = path.rename(desktop.parent / "other")
    path.symlink_to(external, target_is_directory=external.is_dir())
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="needs a FIFO")
def test_reject_special_file_before_read(desktop: Path):
    path = desktop / LINUX / "evidence/deb-driver.log"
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
        (folder / "evidence/deb-driver.log").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="SHA256SUMS"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("name", [DEB, NOTICES, "deb-inventory.json", "deb-verification.json"])
def test_rehashed_tampering(desktop: Path, name: str):
    folder = desktop / LINUX
    path = folder / name
    if name == "deb-verification.json":
        scan = json.loads(path.read_bytes())
        scan["bundle"]["name"] = "other.deb"
        write(path, scan)
    else:
        path.write_bytes(path.read_bytes() + (b"!" if name == DEB else b" "))
    checksums(folder)
    with pytest.raises(ValueError, match="inputs"):
        desktop_files(desktop, COMMIT)


def test_reject_inspection_renamed_as_verification(desktop: Path):
    folder = desktop / WINDOWS
    path = folder / "nsis-verification.json"
    inspection = json.loads(path.read_bytes())
    del inspection["inventory"], inspection["differences"]
    inspection["payload"] = inspection["files"]
    write(path, inspection)
    checksums(folder)
    with pytest.raises(ValueError, match="unverified"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("broken", [b'{"commit":"a","commit":"b"}', b"NaN", b"{", b"[]", b"\xff"])
def test_strict_json(desktop: Path, broken: bytes):
    folder = desktop / MAC
    (folder / "verification.json").write_bytes(broken)
    checksums(folder)
    with pytest.raises(ValueError):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize(
    ("os_name", "name", "keys", "replacement"),
    [
        (MAC, "verification", "verified", ["dmg-verification.json"] * 2),
        (MAC, "verification", "targets", ["aarch64-apple-darwin"]),
        (LINUX, "verification", "formats", ["deb"]),
        (LINUX, "verification", "commit", "a" * 40),
        (LINUX, "verification", "embeddedAssets/exams~1catalog.js", "a" * 64),
        (WINDOWS, "verification", "catalogue/exams", [{"id": "fx-mini"}]),
        (WINDOWS, "nsis-verification", "nsis/name", "missing.nsi"),
        (WINDOWS, "nsis-verification", "binaries/launcher/sha256", "b" * 64),
        (WINDOWS, "nsis-verification", "differences", []),
        (WINDOWS, "nsis-verification", "kind", "deb"),
        (WINDOWS, "nsis-verification", "status", "unverified"),
        (LINUX, "deb-verification", "control", {}),
        (LINUX, "deb-verification", "binaries/native/type", "PE"),
        (LINUX, "deb-verification", "binaries/native/imports", ["libpython3.so"]),
        (LINUX, "deb-verification", "installed/extra", "a" * 64),
        (LINUX, "deb-verification", "binaries/payload~1usr~1bin~1practice-exam/sha256", "a" * 64),
        (LINUX, "deb-inventory", "osProvided", [{"name": "python3", "formats": ["deb"]}]),
        (LINUX, "deb-verification", "native/sha256", "a" * 64),
        (LINUX, "deb-inventory", "generator", "native-inventory-rust-notices"),
        (LINUX, "deb-inventory", "inputs/cargoLock", "a" * 64),
        (LINUX, "deb-inventory", "inputs/policy", None),
        (LINUX, "deb-inventory", "inputs/notices", "a" * 64),
        (LINUX, "deb-inventory", "components/0/approval", None),
        (LINUX, "deb-inventory", "crates/runtime/0/approval", "pending"),
        (LINUX, "deb-inventory", "crates/runtime/0/notice", []),
        (LINUX, "deb-inventory", "binaries", {}),
        (LINUX, "deb-inventory", "runtime", ["cargo:practice-exam@0.1.0"]),
        (MAC, "dmg-inventory", "targets", []),
        (MAC, "zip-inventory", "inputs/bundle/name", "other.zip"),
        (WINDOWS, "nsis-inventory", "inputs/uninstaller/sha256", "c" * 64),
        (WINDOWS, "evidence/nsis-session", "errors", ["launch failed"]),
        (WINDOWS, "evidence/nsis-session", "phases", [{"name": "teardown"}]),
        (LINUX, "deb-verification", "differences", {}),
        (MAC, "zip-verification", "binaries/native/imports", None),
        (WINDOWS, "evidence/nsis-page", "origin", "tauri://localhost"),
        (LINUX, "evidence/appimage-provenance", "output", "0" * 64),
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


@pytest.mark.parametrize(
    ("os_name", "kind", "file"),
    [
        (LINUX, "deb", DEB),
        (LINUX, "appimage", IMAGE),
        (MAC, "dmg", DMG),
        (MAC, "zip", ZIP),
        (WINDOWS, "nsis", NSIS),
    ],
)
def test_package_signature(desktop: Path, os_name: str, kind: str, file: str):
    folder = desktop / os_name
    (folder / file).write_bytes(b"these bytes are not an installer")
    if kind == "appimage":
        write(
            folder / "evidence/appimage-provenance.json",
            {"output": record(folder / file)["sha256"]},
        )
    checksums(folder)
    with pytest.raises(ValueError, match="signature"):
        desktop_files(desktop, COMMIT)


def test_zip_must_contain_the_dmg_app(desktop: Path):
    folder = desktop / MAC
    path = folder / "zip-verification.json"
    scan = json.loads(path.read_bytes())
    scan["files"]["Practice Exam.app/Contents/Info.plist"] = digest(b"different plist")
    scan["installed"]["Contents/Info.plist"] = digest(b"different plist")
    write(path, scan)
    checksums(folder)
    with pytest.raises(ValueError, match="DMG and archived app differ"):
        desktop_files(desktop, COMMIT)


@pytest.mark.parametrize("extra", ["../outside", "other.pyc", "pkg/libpython.so", "unexpected.dll"])
def test_unaccounted_payload_even_if_installed(desktop: Path, extra: str):
    folder = desktop / LINUX
    path = folder / "deb-verification.json"
    scan = json.loads(path.read_bytes())
    scan["files"][extra] = scan["installed"][extra] = digest(b"extra")
    write(path, scan)
    checksums(folder)
    with pytest.raises(ValueError, match="invalid tree entry|unaccounted binary"):
        desktop_files(desktop, COMMIT)


def test_combined_notice_checked_independently_of_rust_suffix(desktop: Path):
    folder = desktop / WINDOWS
    path = folder / NOTICES
    path.write_bytes(path.read_bytes().replace(b"web", b"different web text"))
    checksums(folder)
    with pytest.raises(ValueError, match="packaged notices"):
        desktop_files(desktop, COMMIT)
