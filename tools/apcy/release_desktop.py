"""Read-only intake of the Linux AppImage and its local verification reports."""

import hashlib
import re
import stat
from collections import Counter
from pathlib import Path

from apcy.yamlio import LoadError, load_json

_TARGET = "x86_64-alpine-linux-musl"
_PACKAGE = "Practice_Exam-release-x86_64.AppImage"
_RUNTIME_SHA = "617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46"
_SHELL = {"name": "practice-exam", "version": "0.1.0"}
_SHELL_ID = f"cargo:{_SHELL['name']}@{_SHELL['version']}"
# The libraries build.sh writes itself in place of ones the app never runs.
_STAND_IN = re.compile(r"usr/lib/(libgallium-[0-9.]+\.so|libflite[a-z0-9_]*\.so\.1)")
_NOTICES = "THIRD-PARTY-LICENSES.txt"
_DOC = "usr/share/doc/practice-exam/"
_APK_LOCK = Path(__file__).resolve().parents[2] / "app/scripts/desktop-alpine/apk.lock"
_RUST_POLICY = _APK_LOCK.parents[1] / "native-inventory.policy.json"
_SKILLS = Path(__file__).resolve().parents[2] / "trainer/skills.json"
_RUST = b"RUST CRATES LINKED INTO THE DESKTOP SHELL\n"
_MANDATORY_CHECKS = {
    "page: the packaged release catalogue and rendered content match",
    "processes: program and both WebKit helpers run through the bundled loader",
    "processes: no host library or executable code is mapped",
}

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


def _checksums(root: Path) -> dict[str, str]:
    names = {
        _NOTICES,
        _PACKAGE,
        "verification.json",
        "appimage-inventory.json",
        "appimage-verification.json",
    }
    _entries(root, {"evidence"}, names | {"SHA256SUMS"})
    captures = {
        "expected-page.json",
        "appimage-page.json",
        "appimage-driver.log",
        "appimage-window.png",
        "appimage-build.json",
        "embedded-check.json",
        "release-data.json",
        "alpine-packages.tsv",
        "file-owners.tsv",
        "matrix.json",
        "notice-files.tsv",
        "rust-crates.json",
    }
    _entries(root / "evidence", set(), captures)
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


def _signature(path: Path) -> None:
    with path.open("rb") as stream:
        header = stream.read(11)
    _require(
        header[:4] == b"\x7fELF" and header[8:11] == b"AI\x02",
        f"invalid AppImage signature in {path.name}",
    )


def _trainer_assets(assets) -> set:
    """The Trainer's embedded files (#526): none, or the index, figures and every pack of
    each program that has any, and the two scripts of its Licences page (#606)."""
    names = {name for name in assets if name.startswith("trainer/")}
    if not names:
        return names
    licences = {"licences/index.js", "licences/texts.js"}
    programs: dict[str, set[str]] = {}
    for skill in load_json(_SKILLS)["skills"]:
        programs.setdefault(skill["program"], set()).add(f"trainer/packs/{skill['id']}.js")
    held = [packs for packs in programs.values() if packs & names]
    packs = {"trainer/index.js"}.union(*held)
    figure = r"trainer/figures/[a-z0-9-]+/[a-z0-9][a-z0-9._-]*\.svg"
    _require(
        bool(held) and packs <= names and all(re.fullmatch(figure, name) for name in names - packs),
        "incomplete or unexpected Trainer bank",
    )
    return names | licences


def _summary(root: Path, commit: str) -> dict:
    report = _json(root / "verification.json")
    assets = report["embeddedAssets"]
    catalogue = report["catalogue"]
    _require(
        report
        == {
            "commit": commit,
            "targets": [_TARGET],
            "formats": ["appimage"],
            "verified": ["appimage-verification.json"],
            "catalogue": catalogue,
            "embeddedAssets": assets,
            "inputManifest": report["inputManifest"],
        }
        and _hash(report["inputManifest"]),
        "wrong commit, targets, formats, verified reports or input manifest in verification.json",
    )
    exams = catalogue["exams"]
    plans = report.get("planCatalogue", [])
    _require(
        catalogue == {"schema_version": 1, "exams": exams}
        and type(catalogue["schema_version"]) is int
        and isinstance(exams, list),
        "invalid desktop catalogue",
    )
    _require(isinstance(plans, list), "invalid release plan catalogue")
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
    expected = set(scripts)
    plan_ids = set()
    for plan in plans:
        _require(isinstance(plan, dict), "invalid release plan")
        key = plan["id"]
        directory = plan["directory"]
        form = key.rsplit("/", 1)[-1]
        _require(
            re.fullmatch(r"[a-z0-9][a-z0-9-]*/[^/]+/[a-z0-9][a-z0-9-]*", key)
            and re.fullmatch(r"exams/[a-z0-9][a-z0-9-]*", directory)
            and directory == f"exams/{form}"
            and key not in plan_ids
            and type(plan["sections"]) is int
            and plan["sections"] > 0
            and type(plan["number"]) is int
            and plan["number"] > 0
            and all(
                _text(plan[field])
                for field in ("title", "profile", "program_title", "edition_title")
            )
            and _hash(plan["hash"])
            and _hash(plan["manifestHash"]),
            "invalid versioned release plan",
        )
        plan_ids.add(key)
        for field in ("questions", "answers"):
            expected.update(
                f"{directory}/{field}/{part}.js" for part in ("mcq-a", "mcq-b", "frq-a", "frq-b")
            )
        expected.add(f"{directory}/plan.js")
        prefix = directory + "/"
        _require(
            isinstance(assets, dict)
            and all(
                re.fullmatch(
                    re.escape(prefix) + r"(?:route-keys|figures)/[a-z0-9][a-z0-9._-]*\.js", name
                )
                for name in assets
                if name.startswith(prefix) and "/route-keys/" in name
            ),
            "invalid versioned route key",
        )
        expected.update(
            name
            for name in assets
            if name.startswith(prefix) and ("/route-keys/" in name or "/figures/" in name)
        )
    for plan in plans:
        prefix = plan["directory"] + "/"
        for name in assets:
            if name.startswith(prefix):
                _require(
                    bool(
                        re.fullmatch(
                            re.escape(prefix)
                            + r"(?:plan\.js|(?:questions|answers|route-keys)/"
                            + r"[a-z0-9][a-z0-9._-]*\.js|figures/"
                            + r"[a-z0-9][a-z0-9._-]*\.svg)",
                            name,
                        )
                    ),
                    "unexpected versioned asset",
                )
    _require(
        isinstance(assets, dict) and all(map(_hash, assets.values())), "invalid embedded hashes"
    )
    _require(len(plan_ids) == len(plans), "duplicate versioned release plan")
    report["planCatalogue"] = plans
    return report


def _launches(root: Path, summary: dict, hashes: dict, lock: bytes) -> None:
    evidence = root / "evidence"
    expected = _json(evidence / "expected-page.json")
    catalogue = summary["catalogue"]
    items = [exam["id"] for exam in catalogue["exams"]]
    mixed_expected = "planCatalogue" in expected
    _require(
        _names(expected["lines"])
        and type(expected["alerts"]) is int
        and expected.get("title") == "Practice Exam"
        and expected.get("catalogue") == catalogue
        and expected.get("items") == items
        and expected["alerts"] == (0 if items or expected.get("planCatalogue") else 1)
        and (
            mixed_expected
            or expected
            == {
                "title": "Practice Exam",
                "items": items,
                "catalogue": catalogue,
                "lines": expected["lines"],
                "alerts": 0 if items else 1,
            }
        ),
        "wrong expected-page.json",
    )
    page = _json(evidence / "appimage-page.json")
    if mixed_expected:
        rendered = {key: value for key, value in expected.items() if key != "programCards"}
        lines = list(page.get("lines", []))
        index = expected["lines"].index("Program")
        if lines[index] == "Program" + expected["programs"][0]["title"]:
            lines[index : index + 1] = ["Program", expected["programs"][0]["title"]]
        _require(
            page == {**rendered, "origin": "tauri://localhost", "lines": page.get("lines")}
            and lines == expected["lines"],
            "wrong AppImage launch page",
        )
    else:
        _require(page == {**expected, "origin": "tauri://localhost"}, "wrong AppImage launch page")
    release = _json(evidence / "release-data.json")
    plans = release.get("planCatalogue", [])
    _require(isinstance(plans, list), "invalid release plan catalogue")
    plan_ids = set()
    expected_assets = {"app.js", "exams/catalog.js"}
    for exam in catalogue["exams"]:
        expected_assets.update((exam["questions"], exam["answers"]))
    for plan in plans:
        _require(isinstance(plan, dict), "invalid versioned release plan")
        key = plan["id"]
        directory = plan["directory"]
        form = key.rsplit("/", 1)[-1]
        _require(
            plan.keys()
            == {
                "id",
                "title",
                "directory",
                "hash",
                "manifestHash",
                "profile",
                "sections",
                "program_title",
                "edition_title",
                "number",
            }
            and re.fullmatch(r"[a-z0-9][a-z0-9-]*/[^/]+/[a-z0-9][a-z0-9-]*", key)
            and re.fullmatch(r"exams/[a-z0-9][a-z0-9-]*", directory)
            and directory == f"exams/{form}"
            and key not in plan_ids
            and all(
                _text(plan[field])
                for field in ("title", "profile", "program_title", "edition_title")
            )
            and _hash(plan["hash"])
            and _hash(plan["manifestHash"])
            and type(plan["sections"]) is int
            and plan["sections"] > 0
            and type(plan["number"]) is int
            and plan["number"] > 0,
            "invalid versioned release plan",
        )
        plan_ids.add(key)
        expected_assets.add(directory + "/plan.js")
        modules = {}
        profile_modules = {
            "calculus-bc/1": {"mcq-a", "mcq-b", "frq-a", "frq-b"},
            "sat/1": {"r1", "r2-lower", "r2-upper", "m1", "m2-lower", "m2-upper"},
        }.get(plan["profile"])
        expected_profile = (
            "calculus-bc/1"
            if key.startswith("calculus-bc/")
            else "sat/1"
            if key.startswith("sat/")
            else None
        )
        _require(
            profile_modules is not None and plan["profile"] == expected_profile,
            "unknown or mismatched production release profile",
        )
        route_modules = {"m1", "r1"} if plan["profile"] == "sat/1" else set()
        for name in summary["embeddedAssets"]:
            match = re.fullmatch(
                re.escape(directory) + r"/(questions|answers)/([a-z0-9][a-z0-9-]*)\.js", name
            )
            if match:
                modules.setdefault(match[2], set()).add(match[1])
                expected_assets.add(name)
            if name.startswith(directory + "/route-keys/"):
                _require(
                    bool(
                        re.fullmatch(
                            re.escape(directory) + r"/route-keys/[a-z0-9][a-z0-9-]*\.js", name
                        )
                    ),
                    "invalid route key asset",
                )
                expected_assets.add(name)
            if name.startswith(directory + "/figures/"):
                _require(
                    bool(
                        re.fullmatch(
                            re.escape(directory) + r"/figures/[a-z0-9][a-z0-9._-]*\.svg", name
                        )
                    ),
                    "invalid versioned figure",
                )
                expected_assets.add(name)
        _require(
            set(modules) == profile_modules
            and all(kinds == {"questions", "answers"} for kinds in modules.values()),
            "incomplete versioned question or answer inventory",
        )
        route_names = [
            name
            for name in summary["embeddedAssets"]
            if name.startswith(directory + "/route-keys/")
        ]
        route_matches = [
            re.fullmatch(re.escape(directory) + r"/route-keys/([a-z0-9][a-z0-9-]*)\.js", name)
            for name in route_names
        ]
        _require(all(route_matches), "invalid versioned route key asset")
        routes = {match[1] for match in route_matches}
        _require(routes == route_modules, "wrong versioned route key inventory")
    _require(len(plan_ids) == len(plans), "duplicate release plan id")
    if not plans:
        expected_assets.update(
            name
            for name in summary["embeddedAssets"]
            if re.fullmatch(r"exams/exam-[1-5]/figures/[a-z0-9][a-z0-9._-]*\.svg", name)
        )
    else:
        expected_assets.update(
            name
            for name in summary["embeddedAssets"]
            if re.fullmatch(r"exams/exam-[1-5]/figures/[a-z0-9][a-z0-9._-]*\.svg", name)
        )
    expected_assets.update(_trainer_assets(summary["embeddedAssets"]))
    _require(
        set(summary["embeddedAssets"]) == expected_assets,
        "embedded assets do not match the complete catalogue inventory",
    )
    if plans:
        _require(
            release
            == {
                "catalogue": catalogue,
                "planCatalogue": plans,
                "expected": expected,
                "hashes": summary["embeddedAssets"],
            },
            "release data differs from the embedded asset summary or expected page",
        )
        _require(
            expected.get("planCatalogue") == plans
            and isinstance(expected.get("programs"), list)
            and len({row.get("id") for row in expected["programs"]}) == len(expected["programs"])
            and expected.get("activeProgram") in {row["id"] for row in expected["programs"]}
            and isinstance(expected.get("programCards"), dict)
            and expected["activeProgram"] in expected["programCards"]
            and expected.get("visibleCards") == expected["programCards"][expected["activeProgram"]],
            "invalid selected program capture",
        )
        grouped = {}
        titles = {}
        for exam in catalogue["exams"]:
            program = exam.get("program", "cyber")
            program_title = exam.get(
                "program_title", "Cybersecurity" if program == "cyber" else None
            )
            _require(_text(program) and _text(program_title), "invalid legacy program metadata")
            _require(
                program not in titles or titles[program] == program_title,
                "conflicting program titles",
            )
            titles[program] = program_title
            grouped.setdefault(program, []).append(
                {
                    "id": exam["id"],
                    "title": f"Practice Exam {int(exam['id'][5:])}",
                    "meta": (
                        f"{exam['question_count']} multiple-choice questions and a written section"
                    ),
                    "status": "Not started",
                }
            )
        for plan in plans:
            program = plan["id"].split("/", 1)[0]
            program_title = plan["program_title"]
            _require(
                program not in titles or titles[program] == program_title,
                "conflicting program titles",
            )
            titles[program] = program_title
            grouped.setdefault(program, []).append(
                {
                    "id": plan["id"],
                    "title": f"Practice Exam {plan['number']}",
                    "meta": (
                        "Versioned form in 1 section"
                        if plan["sections"] == 1
                        else f"Versioned form in {plan['sections']} sections"
                    ),
                    "status": "Not started",
                }
            )
        derived_programs = [
            {"id": program, "title": titles[program], "checked": index == 0}
            for index, program in enumerate(grouped)
        ]
        derived_cards = {program: cards for program, cards in grouped.items()}
        _require(
            expected["programs"] == derived_programs
            and expected["programCards"] == derived_cards
            and expected["activeProgram"] == derived_programs[0]["id"]
            and expected["visibleCards"] == derived_cards[derived_programs[0]["id"]]
            and expected["items"]
            == [card["id"] for card in derived_cards[derived_programs[0]["id"]]],
            "program selection or cards differ from the validated catalogue",
        )
    else:
        _require(
            release
            == {"catalogue": catalogue, "expected": expected, "hashes": summary["embeddedAssets"]},
            "release data differs from the embedded asset summary or expected page",
        )
    build = _json(evidence / "appimage-build.json")
    _require(
        build.keys() == {"appimage", "apkLock", "inputManifest", "runtime", "commit", "clean"}
        and build["appimage"] == hashes[_PACKAGE]
        and build["apkLock"] == hashlib.sha256(lock).hexdigest()
        and build["commit"] == summary["commit"]
        and build["clean"] is True
        and build["inputManifest"] == summary["inputManifest"]
        and build["runtime"] == _RUNTIME_SHA,
        "wrong Alpine AppImage build evidence",
    )
    matrix = _json(evidence / "matrix.json")
    checks = matrix["checks"]
    _require(
        matrix["appimage"]["sha256"] == hashes[_PACKAGE]
        and matrix["appimage"]["file"] == _PACKAGE
        and matrix["distro"] == "fedora45"
        and matrix["session"] == "x11"
        and matrix.get("passed") is True
        and "error" not in matrix
        and isinstance(checks, dict)
        and _MANDATORY_CHECKS <= checks.keys()
        and all(isinstance(row, dict) and row.get("pass") is True for row in checks.values()),
        "wrong AppImage matrix evidence",
    )
    for name in hashes:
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


def _installation(scan: dict, notices: str) -> dict:
    payload, installed = scan["files"], scan["installed"]
    _tree(payload)
    _tree(installed)
    _require("AppRun" in payload, "missing AppImage launcher")
    native = "usr/bin/practice-exam"

    for tree in (payload, installed):
        _require(
            scan["native"] == {"name": native.split("/")[-1], "sha256": tree[native]}
            and _hash(tree[native]),
            "native executable missing or changed",
        )
        packed = [h for name, h in tree.items() if name.split("/")[-1] == _NOTICES]
        _require(packed == [notices], "packaged notices missing or changed")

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
    return {"payload": payload, "installed": installed}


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


def _binaries(scan: dict, inventory: dict, roots: dict) -> None:
    owners = inventory["binaries"]
    native = scan["native"]["sha256"]
    _require(
        isinstance(owners, dict) and owners[native] == _SHELL_ID, "native binary not inventoried"
    )
    expected = {"native": native}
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
            and record["type"] == "ELF"
            and owners[digest] in inventory["runtime"],
            f"unaccounted binary {path}",
        )
        _dependencies(record["imports"])


def _inventory(inventory: dict, roots: dict) -> None:
    _require(
        type(inventory["schema"]) is int
        and inventory["schema"] == 1
        and inventory["generator"] == "native-inventory"
        and inventory["shell"] == _SHELL,
        "wrong inventory schema, generator or shell",
    )
    _require(
        [row["target"] for row in inventory["targets"]] == [_TARGET], "wrong inventory targets"
    )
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


def _alpine(
    root: Path, hashes: dict, lock: bytes, inventory: dict, files: dict, scan: dict
) -> None:
    evidence = root / "evidence"
    for tree in files.values():
        _require(
            tree.get(_DOC + "ALPINE-PACKAGES.tsv") == hashes["evidence/alpine-packages.tsv"],
            "packaged APK inventory changed",
        )
    locked = dict(line.split() for line in lock.decode().splitlines())
    table = (evidence / "alpine-packages.tsv").read_text("utf-8").splitlines()
    _require(
        table[0] == "package\tversion\torigin\tlicense\taports_commit\turl\tfiles\tapk_checksum",
        "invalid APK table header",
    )
    packages = {}
    for line in table[1:]:
        name, version, origin, licence, commit, url, count, checksum = line.split("\t")
        _require(
            all(map(_text, (name, version, origin, licence, commit, url)))
            and name not in packages
            and locked.get(f"{name}={version}") == checksum
            and count.isascii()
            and count.isdecimal()
            and int(count) > 0,
            "invalid or unlocked APK record",
        )
        packages[name] = (version, int(count))
    _require(packages, "missing APK packages")

    owners = {}
    counts = Counter()
    for line in (evidence / "file-owners.tsv").read_text("utf-8").splitlines():
        path, owner = line.split("\t")
        package = owner.removesuffix(" (generated)")
        _require(
            path in files["payload"]
            and path in files["installed"]
            and path not in owners
            and (owner == "built" or package in packages),
            "invalid APK ownership record",
        )
        owners[path] = owner
        if owner != "built":
            counts[package] += 1
    _require(
        counts == {name: record[1] for name, record in packages.items()}, "wrong APK owner counts"
    )
    for location, binary in scan["binaries"].items():
        tree, _, path = location.partition("/")
        if tree not in files:
            continue
        owner = owners[path]
        component = inventory["binaries"][binary["sha256"]]
        if owner == "built":
            expected = {
                "usr/bin/practice-exam": _SHELL_ID,
                "AppRun": "library:apcy-launcher",
                "usr/lib/libapcy-relocate.so": "library:apcy-launcher",
            }.get(path)
            if _STAND_IN.fullmatch(path):
                expected = "library:apcy-launcher"
        else:
            expected = f"library:apk:{owner}@{packages[owner][0]}"
        _require(component == expected, f"wrong binary owner for {path}")

    noticed = set()
    for line in (evidence / "notice-files.tsv").read_text("utf-8").splitlines():
        path, digest = line.split("\t")
        _require(
            path.startswith("licenses/")
            and path not in noticed
            and _hash(digest)
            and all(tree.get(_DOC + path) == digest for tree in files.values()),
            "packaged APK notice missing or changed",
        )
        noticed.add(path)
    _require(noticed, "missing APK notice inventory")
    for tree in files.values():
        observed = {name.removeprefix(_DOC) for name in tree if name.startswith(_DOC + "licenses/")}
        _require(observed == noticed, "incomplete APK notice inventory")

    rust = _json(evidence / "rust-crates.json")
    _require(
        rust["schema"] == 1
        and rust["generator"] == "native-inventory-rust-notices"
        and all(rust[key] == inventory[key] for key in ("shell", "crates", "targets"))
        and all(rust["inputs"][key] == inventory["inputs"][key] for key in ("cargoLock", "notices"))
        and rust["inputs"]["policy"] == hashlib.sha256(_RUST_POLICY.read_bytes()).hexdigest(),
        "locked Rust inventory differs",
    )


def _package(root: Path, hashes: dict, rust: str, lock: bytes) -> None:
    _signature(root / _PACKAGE)
    inventory_name = "appimage-inventory.json"
    inventory = _json(root / inventory_name)
    scan = _json(root / "appimage-verification.json")
    # inspectNative's failure diagnostic lacks both
    # the bound inventory record and the reconciled installation differences.
    keys = set("kind bundle native inventory binaries files installed differences".split())
    _require(
        scan.keys() == keys and scan["kind"] == inventory["format"] == "appimage",
        "missing or unverified AppImage report",
    )
    _require(
        inventory.keys()
        == set(
            "schema generator shell format targets runtime binaries differences "
            "crates components osProvided inputs".split()
        ),
        "invalid AppImage inventory",
    )
    inputs = inventory["inputs"]
    fields = {"cargoLock", "policy", "notices", "native", "bundle"}
    policies = (
        _RUST_POLICY.read_bytes()
        + _APK_LOCK.with_name("licence-policy.json").read_bytes()
        + _APK_LOCK.with_name("runtime-policy.json").read_bytes()
    )
    _require(
        inputs.keys() == fields
        and scan["bundle"] == inputs["bundle"] == {"name": _PACKAGE, "sha256": hashes[_PACKAGE]}
        and scan["inventory"] == {"name": inventory_name, "sha256": hashes[inventory_name]}
        and scan["native"] == inputs["native"]
        and scan["differences"] == inventory["differences"]
        and inputs["notices"] == rust
        and _hash(inputs["cargoLock"])
        and inputs["policy"] == hashlib.sha256(policies).hexdigest(),
        "AppImage report and inventory do not match package inputs",
    )
    _require(
        _json(root / "evidence/embedded-check.json")
        == {
            "native": scan["native"]["sha256"],
            "releaseData": hashes["evidence/release-data.json"],
        },
        "embedding report does not match the native scan or release data",
    )
    roots = _installation(scan, hashes[_NOTICES])
    _inventory(inventory, roots)
    _binaries(scan, inventory, roots)
    _alpine(root, hashes, lock, inventory, roots, scan)


def desktop_files(directory: Path, commit: str) -> list[Path]:
    """Return each file beneath the verified Linux artifact, or raise ValueError."""
    where = directory
    try:
        _require(re.fullmatch("[a-f0-9]{40}", commit), "expected full lowercase commit SHA")
        _require(
            stat.S_ISDIR(directory.lstat().st_mode) and not directory.is_junction(),
            "expected a real desktop directory",
        )
        name = f"desktop-{commit}-Linux-x86_64"
        _entries(directory, {name}, set())
        where = directory / name
        hashes = _checksums(where)
        summary = _summary(where, commit)
        lock = _APK_LOCK.read_bytes()
        _launches(where, summary, hashes, lock)
        notices = (where / _NOTICES).read_bytes()
        web, marker, body = notices.partition(_RUST)
        _require(
            web.startswith(b"Third-party software in this program.\n")
            and web.split(b"\n", 1)[1].strip()
            and marker
            and body.strip(),
            "missing combined web and Rust notices",
        )
        _package(where, hashes, hashlib.sha256(marker + body).hexdigest(), lock)
        return sorted(where / name for name in (*hashes, "SHA256SUMS"))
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
