"""Check the notice index against the source tree without installing the app."""

import hashlib
import json
import re
import tomllib
from pathlib import Path

import yaml
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
NOTICE = (ROOT / "NOTICE.md").read_text(encoding="utf-8")


def rows(heading: str) -> list[list[str]]:
    section = NOTICE.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    table = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.split("|")[1:-1]] for line in table[2:]]


def font_files(directory: Path) -> list[Path]:
    suffixes = {".woff2", ".woff", ".otf", ".ttf", ".ttc"}
    return sorted(path for path in directory.rglob("*") if path.suffix.lower() in suffixes)


def apk_list(name: str, source: str) -> list[str]:
    """A list that scripts/android/apk-dependencies.mjs wrote, still true to its source."""
    lines = (APP / "scripts/android" / name).read_text(encoding="utf-8").splitlines()
    head = [line for line in lines if line.startswith("#")]
    digest = hashlib.sha256((APP / source).read_bytes()).hexdigest()
    assert f"# {source} sha256 {digest}" in head, (
        f"{source} changed: run `node app/scripts/android/apk-dependencies.mjs` "
        "and bring NOTICE.md up to date"
    )
    return lines[len(head) :]


def test_apk_libraries():
    gradle = "src-tauri/gen/android/gradle/verification-metadata.xml"
    listed = apk_list("apk-libraries.txt", gradle)
    assert listed and len(set(listed)) == len(listed)

    shown = []
    for group, libraries, licence, credit in rows("Android app"):
        assert licence == "Apache-2.0" and credit
        for name, version in re.findall(r"`([^`]+)` ([^,]+)", libraries):
            shown.append(f"{group.strip('`')}:{name}:{version}")
    assert sorted(shown) == sorted(listed)

    verified = (APP / gradle).read_text(encoding="utf-8")
    for coordinate in listed:
        group, name, version = coordinate.split(":")
        assert f'<component group="{group}" name="{name}" version="{version}">' in verified, name
    # What the app asks for by name is in the APK.
    build = (APP / "src-tauri/gen/android/app/build.gradle.kts").read_text(encoding="utf-8")
    asked = re.findall(r'^\s*implementation\("([^"]+)"\)', build, re.M)
    assert asked and set(asked) <= set(listed)


def test_apk_crates():
    listed = apk_list("apk-crates.txt", "src-tauri/Cargo.lock")
    lock = tomllib.loads((APP / "src-tauri/Cargo.lock").read_text(encoding="utf-8"))
    locked = {(package["name"], package["version"]) for package in lock["package"]}
    crates = [tuple(line.split(" ", 2)) for line in listed]
    assert crates
    assert {(name, version) for name, version, _ in crates} <= locked
    assert {"tauri", "ndk", "ndk-sys", "jni"} <= {name for name, _, _ in crates}
    assert all(licence for _, _, licence in crates)
    assert "(app/scripts/android/apk-crates.txt)" in NOTICE


def test_rust_standard_library():
    pinned = tomllib.loads((APP / "src-tauri/rust-toolchain.toml").read_text(encoding="utf-8"))
    name = f"Rust standard library {pinned['toolchain']['channel']} (MIT OR Apache-2.0"
    # Once for each program that links it.
    assert " ".join(NOTICE.split()).count(name) == 2


def test_runtime_packages():
    manifest = json.loads((APP / "package.json").read_text(encoding="utf-8"))
    # pnpm records the package manager in a separate YAML document.
    documents = yaml.safe_load_all((APP / "pnpm-lock.yaml").read_text(encoding="utf-8"))
    lock = next(doc for doc in documents if "dependencies" in doc["importers"]["."])
    direct = lock["importers"]["."]["dependencies"]
    assert {name: dep["specifier"] for name, dep in direct.items()} == manifest["dependencies"]

    pending = [(name, dep["version"]) for name, dep in direct.items()]
    runtime = set()
    while pending:
        name, version = pending.pop()
        if (name, version) in runtime:
            continue
        runtime.add((name, version))
        snapshot = lock["snapshots"][f"{name}@{version}"]
        pending.extend(snapshot.get("dependencies", {}).items())

    catalogue = (APP / "src/text/catalogue.ts").read_text(encoding="utf-8").lower()
    labels = {"MIT": "mit license", "BSD-3-Clause": "bsd 3-clause license"}
    listed = []
    for package, version, licence, credit, filename in rows("Web app libraries"):
        name = package.strip("`")
        listed.append((name, version))
        # A package under a choice of licences names the one taken, then the choice.
        taken, _, choice = licence.partition(", elected from ")
        assert f"'{name}, {labels[taken]}'" in catalogue
        assert credit
        names = {"require-from-string": "license"}
        assert filename == f"`{names.get(name, f'LICENSE-{taken}' if choice else 'LICENSE')}`"
        assert not choice or taken in choice.split(" OR ")
    assert sorted(listed) == sorted(runtime)


def test_app_fonts():
    fonts = APP / "src/assets/fonts"
    manifest = json.loads((fonts / "fonts.json").read_text(encoding="utf-8"))
    expected = []
    files = []
    for role in manifest["roles"].values():
        directory = fonts / role["directory"]
        files.extend(directory / face["file"] for face in role["faces"])
        source = role["source"]
        notice = directory / role["licenceFile"]
        text = notice.read_text(encoding="utf-8")
        assert role["copyright"] in text
        assert "SIL OPEN FONT LICENSE Version 1.1" in text
        expected.append(
            [
                role["family"],
                f"`{source['package']}@{source['version']}`",
                str(len(role["faces"])),
                role["copyright"].removeprefix("Copyright ").split(" (")[0],
                f"[{role['licence']}]({notice.relative_to(ROOT).as_posix()})",
            ]
        )
    assert sorted(files) == font_files(fonts)
    assert sorted(rows("App fonts")) == sorted(expected)


def test_print_fonts():
    fonts = ROOT / "tools/apcy/pdf/fonts"
    text = (fonts / "OFL.txt").read_text(encoding="utf-8")
    assert "SIL OPEN FONT LICENSE Version 1.1" in text
    files = []
    for family, version, names, credit, licence in rows("Print fonts"):
        assert any(
            family in block and credit.replace("–", " - ") in block for block in text.split("\n\n")
        )
        assert licence == "OFL-1.1"
        for name in names.split(", "):
            path = fonts / name.strip("`")
            assert path.name.startswith(family.replace(" ", "") + "-")
            # These OpenType name records include the version before the toolchain details.
            assert f"Version {version};".encode("utf-16-be") in path.read_bytes()
            files.append(path)
    assert sorted(files) == font_files(fonts)


def test_appimage_notices():
    # The Alpine and Rust inventories are too long to list, so NOTICE.md
    # names the files the notice gate packs into the AppImage.
    alpine = APP / "scripts/desktop-alpine"
    script = (alpine / "licenses.sh").read_text(encoding="utf-8")
    doc = "usr/share/doc/practice-exam/"
    assert re.search(rf"^DOC=\$A/{re.escape(doc.rstrip('/'))}$", script, re.M)
    # Each name NOTICE.md gives must be the exact destination of a copy.
    destinations = {
        "ALPINE-PACKAGES.tsv": '"$DOC/ALPINE-PACKAGES.tsv"',
        "THIRD-PARTY-LICENSES.txt": '"$DOC/THIRD-PARTY-LICENSES.txt"',
        "appimage-runtime/": '"$DOC/appimage-runtime/$notice"',
        "appimage-runtime/components.json": '"$DOC/appimage-runtime/components.json"',
    }
    for name, destination in destinations.items():
        assert re.search(rf"^\s*cp\b.* {re.escape(destination)}$", script, re.M), name
        assert f"`{name}`" in NOTICE or f"`{doc}{name}`" in NOTICE, name
    # licenses.sh copies this line into the packaged Flite notice.
    advert = "This product includes software developed by Carnegie Mellon University."
    assert advert in NOTICE.splitlines()

    policy = json.loads((alpine / "runtime-policy.json").read_text(encoding="utf-8"))
    runtime, *components = policy["components"]
    assert runtime["name"] == "runtime"
    assert runtime["version"].startswith(policy["revision"])
    expected = [["`runtime`", policy["revision"], runtime["licence"]]] + [
        [f"`{c['name']}`", c["version"], c["licence"]] for c in components
    ]
    assert rows("AppImage runtime") == expected


def test_notice_links():
    tokens = MarkdownIt().enable("table").parse(NOTICE)
    targets = {
        child.attrGet("href")
        for token in tokens
        for child in token.children or []
        if child.type == "link_open"
    }
    assert {"app/scripts/build.mjs", "tools/apcy/pdf/fonts/OFL.txt"} <= targets
    for target in targets:
        assert (ROOT / target).exists(), target
