"""Read-only intake of the verified desktop-bundle artifacts from desktop.yml.

B0.7 does the native extraction, installation and inspection on each OS. Here we
bind the exact uploaded bytes to those reports. Like the release manifest, these
checks require a trusted artifact source. They do not authenticate a CI run.
"""

import hashlib
import mmap
import re
import stat
from pathlib import Path

from apcy.yamlio import LoadError, load_json

# Order is significant in bundles.mjs's verification.json.
_ARTIFACTS = {
    "Linux-x86_64": (["x86_64-unknown-linux-gnu"], ["deb", "appimage"]),
    "macOS-universal": (["aarch64-apple-darwin", "x86_64-apple-darwin"], ["dmg", "zip"]),
    "Windows-x86_64": (["x86_64-pc-windows-msvc"], ["nsis"]),
}
_PACKAGES = {
    "deb": "Practice Exam_0.1.0_amd64.deb",
    "appimage": "Practice Exam_0.1.0_amd64.AppImage",
    "dmg": "Practice Exam_0.1.0_universal.dmg",
    "zip": "Practice Exam.app.zip",
    "nsis": "Practice Exam_0.1.0_x64-setup.exe",
}
_SHELL = {"name": "practice-exam", "version": "0.1.0"}
_SHELL_ID = f"cargo:{_SHELL['name']}@{_SHELL['version']}"
_NOTICES = "THIRD-PARTY-LICENSES.txt"
_RUST = b"RUST CRATES LINKED INTO THE DESKTOP SHELL\n"
_MAC = {"dmg", "zip"}
_LAUNCHERS = {"appimage", "nsis"}
_WINDOWS_PHASES = (
    "preflight driver launch listener ownership webview session window teardown".split()
)

# A positive scan cannot report a path rejected by check-no-python-files.mjs.
_PYTHON_PATH = re.compile(
    r"^(?:python|libpython|pip)|\.(?:py[cdowz]?|whl|egg|dist-info|egg-info)$|"
    r"^(?:__pycache__|site-packages|dist-packages|pyvenv\.cfg|pyproject\.toml|uv\.lock|"
    r"requirements.*\.txt)$",
    re.I,
)


def _require(condition, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _hash(value) -> bool:
    return isinstance(value, str) and bool(re.fullmatch("[a-f0-9]{64}", value))


def _names(value) -> bool:
    return isinstance(value, list) and bool(value) and all(map(_text, value))


def _json(path: Path) -> dict:
    data = load_json(path)
    _require(isinstance(data, dict), f"{path.name} must be an object")
    _require(data.get("status") != "unverified", f"unverified diagnostic {path.name}")
    return data


def _entries(directory: Path, folders: set[str], files: set[str]) -> None:
    """Match just one level. Never descend into an unrecognised path or link."""
    actual = {p.name for p in directory.iterdir()}
    diff = actual ^ (folders | files)
    _require(not diff, f"{directory.name} missing or unexpected entries {sorted(diff)}")
    for name in actual:
        path = directory / name
        mode = path.lstat().st_mode
        if name in folders:
            _require(stat.S_ISDIR(mode) and not path.is_junction(), f"expected directory {path}")
        else:
            _require(stat.S_ISREG(mode) and mode & 0o444, f"expected readable regular file {path}")


def _evidence_names(directory: Path, formats: list[str]) -> set[str]:
    names = {"expected-page.json"}
    for kind in formats:
        if kind in _MAC:
            names.update({f"{kind}-blank.png", f"{kind}-blank.txt"})
            for launch in ("launch", "relaunch"):
                prefix = f"{kind}-{launch}"
                names.update(
                    prefix + suffix for suffix in (".png", ".txt", "-ax.txt", "-window.txt")
                )
                # mac-launch.swift can zoom out up to three times for a full capture.
                for step in range(1, 4):
                    stem = f"{prefix}-zoom-{step}"
                    if not (directory / (stem + ".png")).exists(follow_symlinks=False):
                        break
                    names.update({stem + ".png", stem + ".txt"})
        else:
            names.update(f"{kind}-{suffix}" for suffix in ("driver.log", "window.png", "page.json"))
    if "deb" in formats:
        names.update({"bundler-tools.sha256", "appimage-provenance.json"})
    if "nsis" in formats:
        names.add("nsis-session.json")
    return names


def _checksums(root: Path, formats: list[str]) -> dict[str, str]:
    names = {_NOTICES, "verification.json"}
    for kind in formats:
        names.update({_PACKAGES[kind], f"{kind}-inventory.json", f"{kind}-verification.json"})
    _entries(root, {"evidence"}, names | {"SHA256SUMS"})
    evidence = root / "evidence"
    captures = _evidence_names(evidence, formats)
    _entries(evidence, set(), captures)
    names.update(f"evidence/{name}" for name in captures)

    # Recreate install.mjs's sorted, LF-terminated list. No path provided by
    # the checksum file (or any JSON report) is used for filesystem access.
    hashes = {}
    for name in sorted(names):
        with (root / name).open("rb") as stream:
            hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    expected = "".join(f"{digest}  {name}\n" for name, digest in hashes.items())
    _require((root / "SHA256SUMS").read_bytes() == expected.encode(), "SHA256SUMS mismatch")
    return hashes


def _signature(path: Path, kind: str) -> None:
    # The same container signatures as native-archive.mjs. Do not launch or mount.
    with path.open("rb") as stream:
        with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
            if kind == "nsis":
                valid = data[:2] == b"MZ" and data.find(b"\xef\xbe\xad\xdeNullsoftInst") >= 0
            elif kind == "dmg":
                valid = len(data) >= 512 and data[-512:-508] == b"koly"
            elif kind == "deb":
                valid = data[:21] == b"!<arch>\ndebian-binary"
            elif kind == "appimage":
                valid = data[:4] == b"\x7fELF" and data[8:11] == b"AI\x02"
            else:
                valid = data[:4] == b"PK\x03\x04"
    _require(valid, f"invalid {kind} signature in {path.name}")


def _summary(root: Path, commit: str, targets: list[str], formats: list[str]) -> dict:
    report = _json(root / "verification.json")
    assets = report["embeddedAssets"]
    catalogue = report["catalogue"]
    _require(
        report
        == {
            "commit": commit,
            "targets": targets,
            "formats": formats,
            "verified": [f"{kind}-verification.json" for kind in formats],
            "catalogue": catalogue,
            "embeddedAssets": assets,
        },
        "wrong commit, targets, formats or verified reports in verification.json",
    )
    exams = catalogue["exams"]
    _require(
        catalogue == {"schema_version": 1, "exams": exams}
        and type(catalogue["schema_version"]) is int
        and isinstance(exams, list),
        "invalid desktop catalogue",
    )
    ids = set()
    scripts = {"app.js", "exams/catalog.js"}
    for order, exam in enumerate(exams):
        key = exam["id"]
        _require(re.fullmatch("exam-[1-5]", key) and key not in ids, "invalid desktop exam id")
        ids.add(key)
        _require(
            _hash(exam["hash"])
            and _text(exam["title"])
            and type(exam["order"]) is int
            and type(exam["question_count"]) is int
            and exam
            == {
                "id": key,
                "title": exam["title"],
                "order": order,
                "question_count": 60,
                "hash": exam["hash"],
                "questions": f"exams/{key}.questions.js",
                "answers": f"exams/{key}.answers.js",
            },
            f"invalid catalogue entry for {key}",
        )
        scripts.update({exam["questions"], exam["answers"]})
    _require(
        isinstance(assets, dict) and scripts <= assets.keys() and all(map(_hash, assets.values())),
        "invalid embedded script hashes",
    )
    for name in assets.keys() - scripts:
        figure = re.fullmatch(r"exams/(exam-[1-5])/figures/[a-z0-9][a-z0-9._-]*\.svg", name)
        _require(figure and figure[1] in ids, "unexpected embedded asset")
    return report


def _launches(root: Path, summary: dict, hashes: dict) -> None:
    evidence = root / "evidence"
    expected = _json(evidence / "expected-page.json")
    catalogue = summary["catalogue"]
    items = [exam["id"] for exam in catalogue["exams"]]
    _require(
        _names(expected["lines"])
        and type(expected["alerts"]) is int
        and expected
        == {
            "title": "Practice Exam",
            "items": items,
            "catalogue": catalogue,
            "lines": expected["lines"],
            "alerts": 0 if items else 1,
        },
        "wrong expected-page.json",
    )
    for kind in summary["formats"]:
        if kind in _MAC:
            for launch in ("launch", "relaunch"):
                window = evidence / f"{kind}-{launch}-window.txt"
                _require(
                    window.read_text("utf-8").startswith(f"{launch} Practice Exam, pid "),
                    f"invalid {window.name}",
                )
            continue
        origin = "https://tauri.localhost" if kind == "nsis" else "tauri://localhost"
        _require(
            _json(evidence / f"{kind}-page.json") == {**expected, "origin": origin},
            f"wrong {kind} launch page",
        )
        if kind == "nsis":
            session = _json(evidence / "nsis-session.json")
            _require(
                session["application"] == "practice-exam.exe"
                and session["errors"] == []
                and [p["name"] for p in session["phases"]] == _WINDOWS_PHASES,
                "failed NSIS session",
            )
        if kind == "appimage":
            provenance = _json(evidence / "appimage-provenance.json")
            _require(provenance["output"] == hashes[_PACKAGES[kind]], "wrong AppImage provenance")
            tools = (evidence / "bundler-tools.sha256").read_text("utf-8").splitlines()
            _require(
                any(
                    re.fullmatch(r"[a-f0-9]{64}  linuxdeploy-plugin-appimage[^/]*\.AppImage", line)
                    for line in tools
                ),
                "missing AppImage bundler hash",
            )
    for name in hashes:
        if "-zoom-" in name:
            _require("Choose" in expected["lines"], "unexpected macOS zoom capture")
        if name.endswith(".png"):
            with (root / name).open("rb") as stream:
                _require(stream.read(8) == b"\x89PNG\r\n\x1a\n", f"invalid capture {name}")
        elif name.endswith((".txt", ".log")):
            _require("\0" not in (root / name).read_text("utf-8"), f"invalid text {name}")


def _tree(files: dict) -> None:
    _require(isinstance(files, dict) and files, "missing file inventory")
    for path, digest in files.items():
        _require(
            not re.search(r"[\\:\x00-\x1f]|(?:^|/)\.{0,2}(?:/|$)", path)
            and not any(_PYTHON_PATH.search(part) for part in path.split("/"))
            and isinstance(digest, str)
            and _hash(digest.removeprefix("link:")),
            f"invalid tree entry {path!r}",
        )


def _installation(kind: str, scan: dict, inputs: dict, notices: str) -> dict:
    files, installed = scan["files"], scan["installed"]
    _tree(files)
    _tree(installed)
    payload = files
    roots = {"payload": files, "installed": installed}
    if kind in _MAC:
        prefix = "Practice Exam.app/"
        payload = {
            name[len(prefix) :]: value for name, value in files.items() if name.startswith(prefix)
        }
        _require("Contents/Info.plist" in payload, "missing macOS app")
        native = "Contents/MacOS/practice-exam"
    elif kind == "nsis":
        native = "practice-exam.exe"
        script = scan["nsis"]
        _require(
            script["name"] == "installer.nsi" and _hash(script["sha256"]), "missing NSIS script"
        )
        uninstall = inputs["uninstaller"]
        _tree(uninstall["files"])
        _require(
            uninstall["name"] == "uninstall.exe"
            and _hash(uninstall["sha256"])
            and files["uninstall.exe"] == installed["uninstall.exe"] == uninstall["sha256"],
            "invalid NSIS uninstaller",
        )
        for tree in ("payload", "installed"):
            roots[tree + "/uninstall.exe!"] = uninstall["files"]
    else:
        native = "usr/bin/practice-exam"
        if kind == "deb":
            _tree(scan["control"])
            _require("control" in scan["control"], "missing deb control metadata")
            roots["deb/control"] = scan["control"]
        else:
            _require("AppRun" in files, "missing AppImage launcher")

    for tree in (payload, installed):
        _require(
            scan["native"] == {"name": native.split("/")[-1], "sha256": tree[native]}
            and _hash(tree[native]),
            "native executable missing or changed",
        )
        packed = [h for name, h in tree.items() if name.split("/")[-1] == _NOTICES]
        _require(packed == [notices], "packaged notices missing or changed")

    # The scanner compares just the .app on macOS. Other DMG entries, such
    # as the /Applications link, are inspected but never copied at install.
    changes = [
        key
        for key in sorted(payload.keys() | installed.keys())
        if payload.get(key) != installed.get(key)
    ]
    _require(
        isinstance(scan["differences"], list)
        and [row["path"] for row in scan["differences"]] == changes,
        "unexplained or stale installed tree differences",
    )
    for row in scan["differences"]:
        key = row["path"]
        _require(
            row["extracted"] == payload.get(key)
            and row["installed"] == installed.get(key)
            and _text(row["reason"]),
            f"invalid install difference for {key}",
        )
    return roots


def _dependencies(names: list) -> None:
    _require(isinstance(names, list), "missing dependency list")
    for name in names:
        _require(
            _text(name)
            and not re.search(
                r"python|pypy|pyinstaller|pyo3|pyoxidizer|(?:^|\W)pip\d*\b", name, re.I
            ),
            f"invalid runtime dependency {name!r}",
        )


def _binaries(kind: str, scan: dict, inventory: dict, roots: dict) -> None:
    owners = inventory["binaries"]
    native = scan["native"]["sha256"]
    _require(
        isinstance(owners, dict) and owners[native] == _SHELL_ID, "native binary not inventoried"
    )
    expected = {"native": native}
    if kind in _LAUNCHERS:
        launcher = scan["bundle"]["sha256"]
        _require(owners[launcher].startswith("launcher:"), "unaccounted launcher")
        expected["launcher"] = launcher
    for root, files in roots.items():
        for path, digest in files.items():
            if digest in owners:
                expected[f"{root}/{path}"] = digest
            elif not digest.startswith("link:") and re.search(
                r"\.(?:exe|dll|dylib|so(?:\.\d+)*)$", path, re.I
            ):
                raise ValueError(f"unaccounted binary {path}")
    binary_type = "Mach-O" if kind in _MAC else "PE" if kind == "nsis" else "ELF"
    binaries = scan["binaries"]
    _require(
        isinstance(binaries, dict)
        and binaries.keys() == expected.keys()
        and owners.keys() == set(expected.values()),
        "inventory and scanned binaries differ",
    )
    for path, digest in expected.items():
        record = binaries[path]
        _require(
            _hash(digest)
            and record["sha256"] == digest
            and record["type"] == binary_type
            and owners[digest] in inventory["runtime"],
            f"unaccounted binary {path}",
        )
        _dependencies(record["imports"])


def _inventory(inventory: dict, targets: list[str], roots: dict) -> None:
    _require(
        type(inventory["schema"]) is int
        and inventory["schema"] == 1
        and inventory["generator"] == "native-inventory"
        and inventory["shell"] == _SHELL,
        "wrong inventory schema, generator or shell",
    )
    _require([row["target"] for row in inventory["targets"]] == targets, "wrong inventory targets")
    crates = inventory["crates"]
    _require(
        crates["firstParty"] == [_SHELL]
        and isinstance(crates["buildOnly"], list)
        and isinstance(crates["runtime"], list)
        and crates["runtime"],
        "missing crate inventory",
    )
    for row in inventory["targets"]:
        _require(
            type(row["runtime"]) is int
            and 0 < row["runtime"] <= len(crates["runtime"])
            and type(row["buildOnly"]) is int
            and row["buildOnly"] >= 0,
            "invalid target counts",
        )
    runtime = {_SHELL_ID}
    for crate in crates["runtime"]:
        _require(
            _text(crate["name"])
            and _text(crate["version"])
            and crate["id"] == f"cargo:{crate['name']}@{crate['version']}"
            and _text(crate["expression"])
            and _hash(crate["source"]["sha256"])
            and _text(crate["source"]["registry"])
            and crate["notice"]
            and all(_text(n["file"]) and _hash(n["sha256"]) for n in crate["notice"]),
            "invalid crate record",
        )
        runtime.add(crate["id"])
    components = inventory["components"]
    _require(
        isinstance(components, list) and isinstance(inventory["osProvided"], list),
        "missing component inventory",
    )
    for supplied in inventory["osProvided"]:
        _require(inventory["format"] in supplied["formats"], "wrong OS dependency target")
        _dependencies([supplied["name"], *([supplied["package"]] if "package" in supplied else [])])
    for component in components:
        _require(
            component["kind"] in {"library", "installer", "launcher"}
            and component["name"].startswith(component["kind"] + ":")
            and _text(component["licence"])
            and component["copyright"],
            "invalid component record",
        )
        for proof in component["copyright"]:
            _require(
                _text(proof["path"])
                and _hash(proof["sha256"])
                and (
                    proof["root"] == "policy"
                    or roots[proof["root"]][proof["path"]] == proof["sha256"]
                ),
                "wrong component copyright evidence",
            )
        runtime.add(component["name"])
    for item in [*crates["runtime"], *components]:
        _require(
            _names(item["applied"])
            and _text(item["approval"])
            and not re.search(r"\b(unverified|pending|unapproved)\b", item["approval"], re.I),
            "missing inventory approval",
        )
    _dependencies(inventory["runtime"])
    _require(inventory["runtime"] == sorted(runtime), "runtime and inventory differ")


def _package(
    root: Path, kind: str, targets: list[str], hashes: dict, rust: str
) -> tuple[dict, dict]:
    name = _PACKAGES[kind]
    _signature(root / name, kind)
    inventory_name = f"{kind}-inventory.json"
    inventory = _json(root / inventory_name)
    scan = _json(root / f"{kind}-verification.json")
    # inspectNative's failure diagnostic still has 'payload', and lacks both
    # the bound inventory record and the reconciled installation differences.
    keys = set("kind bundle native inventory binaries files installed differences".split())
    keys.update({"deb": {"control"}, "nsis": {"nsis"}}.get(kind, set()))
    _require(
        scan.keys() == keys and scan["kind"] == inventory["format"] == kind,
        f"missing or unverified {kind} report",
    )
    _require(
        inventory.keys()
        == set(
            "schema generator shell format targets runtime binaries differences "
            "crates components osProvided inputs".split()
        ),
        f"invalid {kind} inventory",
    )
    inputs = inventory["inputs"]
    fields = {"cargoLock", "policy", "notices", "native", "bundle"}
    if kind == "nsis":
        fields.add("uninstaller")
    _require(
        inputs.keys() == fields
        and scan["bundle"] == inputs["bundle"] == {"name": name, "sha256": hashes[name]}
        and scan["inventory"] == {"name": inventory_name, "sha256": hashes[inventory_name]}
        and scan["native"] == inputs["native"]
        and scan["differences"] == inventory["differences"]
        and inputs["notices"] == rust
        and _hash(inputs["cargoLock"])
        and _hash(inputs["policy"]),
        f"{kind} report and inventory do not match package inputs",
    )
    roots = _installation(kind, scan, inputs, hashes[_NOTICES])
    _inventory(inventory, targets, roots)
    _binaries(kind, scan, inventory, roots)
    return inputs, scan["installed"]


def desktop_files(directory: Path, commit: str) -> list[Path]:
    """Return each file beneath the three unpacked artifacts, or raise ValueError."""
    where = directory
    try:
        _require(re.fullmatch("[a-f0-9]{40}", commit), "expected full lowercase commit SHA")
        _require(
            stat.S_ISDIR(directory.lstat().st_mode) and not directory.is_junction(),
            "expected a real desktop directory",
        )
        folders = {f"desktop-{commit}-{suffix}" for suffix in _ARTIFACTS}
        _entries(directory, folders, set())
        paths = []
        common = None
        for suffix, (targets, formats) in _ARTIFACTS.items():
            where = directory / f"desktop-{commit}-{suffix}"
            hashes = _checksums(where, formats)
            summary = _summary(where, commit, targets, formats)
            _launches(where, summary, hashes)
            notices = (where / _NOTICES).read_bytes()
            web, marker, body = notices.partition(_RUST)
            _require(
                web.startswith(b"Third-party software included in app.js.\n")
                and web.split(b"\n", 1)[1].strip()
                and marker
                and body.strip(),
                "missing combined web and Rust notices",
            )
            rust = hashlib.sha256(marker + body).hexdigest()
            # app.js embeds the platform's notices and can differ between OSes.
            exams = {k: v for k, v in summary["embeddedAssets"].items() if k != "app.js"}
            installed = {}
            for kind in formats:
                inputs, installed[kind] = _package(where, kind, targets, hashes, rust)
                match = (summary["catalogue"], exams, inputs["cargoLock"], inputs["policy"])
                _require(common is None or common == match, "inconsistent desktop build inputs")
                common = match
            # bundles.mjs archives the installed DMG app with ditto.
            if "dmg" in installed:
                _require(installed["dmg"] == installed["zip"], "DMG and archived app differ")
            paths.extend(where / name for name in (*hashes, "SHA256SUMS"))
        return sorted(paths)
    except (
        OSError,
        LoadError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        RecursionError,
        ValueError,
    ) as exc:
        raise ValueError(f"{where}: invalid desktop artifact ({exc})") from exc
