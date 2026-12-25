"""Clean-room repository file and application-mark guard."""

from __future__ import annotations

import re
import sys
from pathlib import Path

FORBIDDEN_SEGMENTS = {"bluebook-refs", "clones", "dl", "scratchpad"}
RASTER_SUFFIXES = {
    ".png",
    ".apng",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".tif",
    ".tiff",
    ".webp",
    ".avif",
    ".heic",
    ".heif",
}
EXTRACTED_TEXT_NAMES = {
    "extracted.txt",
    "reference.txt",
    "source.txt",
    "bluebook.txt",
    "ced.txt",
    "ced-extracted.txt",
    "ap-cybersecurity-ced.txt",
}
# Keys and keystores (#544): the release key lives in the desktop keyring, never here.
KEY_SUFFIXES = {".jks", ".keystore", ".bks", ".p12", ".pfx", ".pk8", ".pem", ".key", ".gpg"}
KEY_NAMES = {"keystore.properties"}
# A private key in PEM, such as the keyring entry's text, under any other name.
PRIVATE_KEY = re.compile(rb"^-----BEGIN [A-Z ]*PRIVATE KEY-----", re.MULTILINE)
JKS_MAGIC = b"\xfe\xed\xfe\xed"
APP_MARKS = re.compile(r"College Board|Bluebook|Advanced Placement|AP\s*®", re.IGNORECASE)
_ANDROID = ("app", "src-tauri", "gen", "android")
_ANDROID_MAIN = (*_ANDROID, "app", "src", "main")
# Build output only. The rest of gen/android is committed (#541) and scanned.
SKIPPED_PATHS = {
    ("app", "src-tauri", "target"),
    ("app", "src-tauri", "gen", "schemas"),
    ("app", "src-tauri", "icons"),
    (*_ANDROID, ".gradle"),
    (*_ANDROID, ".kotlin"),
    (*_ANDROID, ".tauri"),
    (*_ANDROID, "build"),
    (*_ANDROID, "buildSrc", ".gradle"),
    (*_ANDROID, "buildSrc", ".kotlin"),
    (*_ANDROID, "buildSrc", "build"),
    (*_ANDROID, "app", "build"),
    (*_ANDROID_MAIN, "jniLibs"),
    (*_ANDROID_MAIN, "java", "dev", "apcyprep", "practice", "generated"),
}


def violations(root: Path) -> list[str]:
    """Return repository policy violations beneath root."""
    found: list[str] = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        parts = relative.parts
        if any(len(parts) > len(skip) and parts[: len(skip)] == skip for skip in SKIPPED_PATHS):
            continue
        ignored = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "node_modules"}
        if any(part in ignored for part in relative.parts):
            continue
        if any(part.lower() in FORBIDDEN_SEGMENTS for part in relative.parts):
            found.append(f"forbidden path segment: {relative}")
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() == ".pdf":
            found.append(f"PDF file: {relative}")
        if path.suffix.lower() in KEY_SUFFIXES or path.name.lower() in KEY_NAMES:
            found.append(f"key or keystore file: {relative}")
        else:
            try:
                with path.open("rb") as file:
                    head = file.read(8192)
            except OSError:
                head = b""
            if head.startswith(JKS_MAGIC):
                found.append(f"key or keystore file: {relative}")
            elif PRIVATE_KEY.search(head):
                found.append(f"private key: {relative}")
        if (
            path.suffix.lower() in RASTER_SUFFIXES
            and not (
                relative.parts[:3] == ("app", "src", "assets")
                and len(relative.parts) >= 4
                and relative.parts[3] == "own"
            )
            and not (relative.parts[:2] == ("study", "assets"))
        ):
            found.append(f"raster image outside allowed assets: {relative}")
        if path.name.lower() in EXTRACTED_TEXT_NAMES or re.search(
            r"(?:extracted|reference|source)[-_ ]text|(?:ced|ap-cybersecurity-ced)[-_ ]extracted",
            path.name,
            re.IGNORECASE,
        ):
            found.append(f"extracted reference text file: {relative}")
        if relative.parts[0] in ("app", "trainer"):  # both are shown in the app
            try:
                content = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for match in APP_MARKS.finditer(content):
                found.append(f"prohibited app mark {match.group(0)!r}: {relative}")
    return found


def main() -> int:
    errors = violations(Path.cwd())
    if errors:
        print("Clean-room guard failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Clean-room guard passed: {Path.cwd()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
