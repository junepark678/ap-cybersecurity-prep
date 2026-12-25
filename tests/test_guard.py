from pathlib import Path

import pytest
from apcy.guard import violations


@pytest.mark.parametrize(
    ("relative_path", "content", "expected"),
    [
        ("reference.pdf", b"", "PDF file"),
        ("outside/image.png", b"png", "raster image"),
        ("outside/image.avif", b"avif", "raster image"),
        ("outside/image.heic", b"heic", "raster image"),
        ("scratchpad/notes.md", b"notes", "forbidden path segment"),
        ("ced-extracted.txt", b"reference", "extracted reference text file"),
        ("ap-cybersecurity-ced.txt", b"reference", "extracted reference text file"),
        ("app/index.html", b"College Board", "prohibited app mark"),
        ("app/index.html", b"Bluebook", "prohibited app mark"),
        ("app/index.html", b"Advanced Placement", "prohibited app mark"),
        ("app/index.html", "AP®".encode(), "prohibited app mark"),
        ("release.jks", b"seeded", "key or keystore file"),
        ("app/release.keystore", b"seeded", "key or keystore file"),
        ("app/src-tauri/release.p12", b"seeded", "key or keystore file"),
        ("release.PFX", b"seeded", "key or keystore file"),
        ("release.bks", b"seeded", "key or keystore file"),
        ("release.pk8", b"seeded", "key or keystore file"),
        ("release.pem", b"seeded", "key or keystore file"),
        ("release.key", b"seeded", "key or keystore file"),
        ("trainer-signing-key.gpg", b"seeded", "key or keystore file"),
        ("app/keystore.properties", b"seeded", "key or keystore file"),
        ("notes.txt", b"-----BEGIN PRIVATE KEY-----\nseeded\n", "private key"),
        (
            "app/entry",
            b"-----BEGIN CERTIFICATE-----\nx\n-----BEGIN PRIVATE KEY-----\n",
            "private key",
        ),
        ("docs/old.md", b"text\n-----BEGIN RSA PRIVATE KEY-----\n", "private key"),
        ("app/release.bin", b"\xfe\xed\xfe\xed\x00\x00\x00\x02", "key or keystore file"),
    ],
)
def test_guard_rejects_seeded_cases(
    tmp_path: Path, relative_path: str, content: bytes, expected: str
) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)

    assert any(expected in item for item in violations(tmp_path))


def test_guard_goes_on_past_a_file_it_cannot_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "locked.txt").write_bytes(b"notes")
    (tmp_path / "release.jks").write_bytes(b"seeded")
    opened = Path.open

    def denied(path: Path, *args, **kwargs):
        if path.name == "locked.txt":
            raise PermissionError(path)
        return opened(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", denied)

    assert violations(tmp_path) == ["key or keystore file: release.jks"]


@pytest.mark.parametrize("relative_path", ["app/src/assets/own/art.png", "study/assets/art.png"])
def test_guard_allows_owned_assets(tmp_path: Path, relative_path: str) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"png")

    assert violations(tmp_path) == []


def test_guard_scans_app_marks_after_invalid_utf8(tmp_path: Path) -> None:
    target = tmp_path / "app" / "index.html"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"\xff Bluebook")

    assert any("prohibited app mark" in item for item in violations(tmp_path))


def test_guard_skips_installed_node_dependencies(tmp_path: Path) -> None:
    target = tmp_path / "node_modules" / "package" / "reference.pdf"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"")

    assert violations(tmp_path) == []


@pytest.mark.parametrize(
    "relative_path",
    ["app/src-tauri/icons/icon.png", "app/src-tauri/icons/nested/icon.png"],
)
def test_guard_skips_tauri_icons(tmp_path: Path, relative_path: str) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"png")

    assert violations(tmp_path) == []


@pytest.mark.parametrize(
    "directory",
    ["target", "gen/schemas", "gen/android/app/build", "gen/android/app/src/main/jniLibs"],
)
def test_guard_skips_non_utf8_tauri_generated_files(tmp_path: Path, directory: str) -> None:
    target = tmp_path / "app" / "src-tauri" / directory / "nested" / "generated.bin"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"\xff Bluebook")

    assert violations(tmp_path) == []


@pytest.mark.parametrize(
    "relative_path",
    [
        "app/src-tauri/src/image.png",
        "app/src-tauri/capabilities/image.png",
        "app/src/image.png",
    ],
)
def test_guard_still_rejects_png_outside_tauri_icons(tmp_path: Path, relative_path: str) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"png")

    assert any(relative_path in item for item in violations(tmp_path))


@pytest.mark.parametrize(
    "relative_path",
    [
        "app/src-tauri/tauri.conf.json",
        "app/src-tauri/src/main.rs",
        "app/src-tauri/owned-file.txt",
        "app/src-tauri/target",
        "app/src-tauri/gen",
        "app/src-tauri/icons",
    ],
)
def test_guard_still_rejects_app_marks_in_tauri_source(tmp_path: Path, relative_path: str) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("Bluebook", encoding="utf-8")

    assert any(relative_path in item and "Bluebook" in item for item in violations(tmp_path))


@pytest.mark.parametrize(
    "relative_path",
    [
        "app/src-tauri/target-notes/file.txt",
        "app/target/file.txt",
        "app/src-tauri/icons-src/file.txt",
    ],
)
def test_guard_does_not_skip_lookalike_paths(tmp_path: Path, relative_path: str) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("Bluebook", encoding="utf-8")

    assert any(relative_path in item and "Bluebook" in item for item in violations(tmp_path))


@pytest.mark.parametrize(
    "relative_path",
    [
        "app/src-tauri/gen/android/app/src/main/res/values/strings.xml",
        "app/src-tauri/gen/android/buildSrc/build.gradle.kts",
        "app/src-tauri/gen/other/file.txt",
    ],
)
def test_guard_scans_committed_android_files(tmp_path: Path, relative_path: str) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("Bluebook", encoding="utf-8")

    assert any(relative_path in item for item in violations(tmp_path))


def test_guard_handles_non_utf8_tauri_source_as_before(tmp_path: Path) -> None:
    target = tmp_path / "app" / "src-tauri" / "src" / "main.rs"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"\xff Bluebook")

    assert any("prohibited app mark" in item and "main.rs" in item for item in violations(tmp_path))


def test_protocol_constraints_match_canonical_copy() -> None:
    protocol = Path("docs/clean-room/protocol.md").read_bytes()
    canonical = Path("docs/clean-room/constraints.txt").read_bytes()
    start = protocol.index(b"```text\n") + len(b"```text\n")
    end = protocol.index(b"\n```", start)

    assert protocol[start:end] + b"\n" == canonical
