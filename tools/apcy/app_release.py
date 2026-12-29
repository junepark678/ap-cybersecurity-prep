"""Qualify local app builds, then promote those exact bytes through GitHub Releases."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from apcy.release_desktop import desktop_files

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / "release/apps"
REPO = "junepark678/ap-cybersecurity-prep"
SIGNING = "app/src-tauri/android-signing.json"
CONFIG = "app/src-tauri/tauri.conf.json"
IMAGE = "Practice_Exam-release-x86_64.AppImage"
NOTICES = "THIRD-PARTY-LICENSES.txt"
ABIS = {"arm64": "arm64-v8a", "x86_64": "x86_64"}
VERSION = r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True).strip()


def digest(path):
    require(path.is_file() and not path.is_symlink(), f"expected regular file: {path}")
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encoded(data):
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()


def validate_tag(tag):
    require(re.fullmatch(rf"v{VERSION}(-rc\.[1-9]\d*)?", tag, re.ASCII), "expected vX.Y.Z[-rc.N]")


def git_json(commit, path):
    return json.loads(run("git", "show", f"{commit}:{path}"))


def identity(tag, target, android, desktop):
    validate_tag(tag)
    for sha in (target, android, desktop):
        require(re.fullmatch("[0-9a-f]{40}", sha), "expected full commit SHA")
        run("git", "merge-base", "--is-ancestor", sha, target)
    version = tag[1:].split("-")[0]
    for sha in (android, desktop, target):
        require(git_json(sha, CONFIG)["version"] == version, f"wrong app version at {sha}")
    code = int(run("git", "show", "-s", "--format=%ct", android)) // 60
    cert = git_json(target, SIGNING)["certificateSha256"]
    require(re.fullmatch("[0-9a-f]{64}", cert), "missing signing certificate")
    require(git_json(android, SIGNING)["certificateSha256"] == cert, "certificate changed")
    return {
        "tag": tag,
        "target": target,
        "version": version,
        "androidCommit": android,
        "desktopCommit": desktop,
        "versionCode": code,
        "certificateSha256": cert,
    }


def apk_name(info, abi):
    return f"trainer-{info['version']}-{info['versionCode']}-{abi}.apk"


def verify_apk(path, info, abi):
    sdk = Path(os.environ.get("ANDROID_HOME", Path.home() / "Android/Sdk"))
    tools = sdk / "build-tools/36.0.0"
    certs = run(tools / "apksigner", "verify", "--verbose", "--print-certs", path)
    for scheme in ("v2", "v3"):
        require(
            re.search(rf"^Verified using {scheme} scheme.*: true$", certs, re.M),
            f"missing {scheme} signature",
        )
    require(
        re.findall(r"^Signer #\d+ certificate SHA-256 digest: (.+)$", certs, re.M)
        == [info["certificateSha256"]],
        "unexpected APK signer",
    )
    badging = run(tools / "aapt2", "dump", "badging", path)
    expected = (
        f"package: name='dev.apcyprep.practice' versionCode='{info['versionCode']}' "
        f"versionName='{info['version']}'"
    )
    require(
        badging.startswith(expected)
        and "application-debuggable" not in badging
        and f"native-code: '{ABIS[abi]}'" in badging.splitlines(),
        f"wrong package, version, ABI or debuggable APK: {path.name}",
    )


def compare_payload(unsigned, signed):
    with zipfile.ZipFile(unsigned) as before, zipfile.ZipFile(signed) as after:
        names = before.namelist()
        require(
            names
            and names == after.namelist()
            and len(names) == len(set(names))
            and all(before.read(name) == after.read(name) for name in names),
            "signed APK payload differs from clean build",
        )


def compare_bank(report, bank):
    hashes = {k: v for k, v in report["hashes"].items() if k.startswith("trainer/")}
    actual = {
        "trainer/" + p.relative_to(bank).as_posix(): digest(p)
        for p in bank.rglob("*")
        if not p.is_dir()
    }
    skills = json.loads((ROOT / "trainer/skills.json").read_text())["skills"]
    require(
        "trainer/index.js" in hashes
        and hashes == actual
        and all(f"trainer/packs/{s['id']}.js" in hashes for s in skills),
        "incomplete or different Trainer banks",
    )
    require(
        len(report["catalogue"]["exams"]) == 5 and len(report["planCatalogue"]) == 10,
        "expected all 15 desktop forms",
    )
    return hashlib.sha256(encoded(hashes)).hexdigest()


def qualify(tag, target, desktop, android):
    (summary,) = desktop.glob("*/verification.json")
    rev = json.loads(summary.read_text())["commit"]
    desktop_files(desktop, rev)
    folder = summary.parent
    build = android / "out"
    commit = (build / "built-from").read_text().strip()
    info = identity(tag, target, commit, rev)
    signing = json.loads((ROOT / SIGNING).read_text())
    require(info["versionCode"] >= signing["lastPublishedVersionCode"], "Android downgrade")
    require(info["certificateSha256"] == signing["certificateSha256"], "untrusted certificate")
    report = json.loads((folder / "evidence/release-data.json").read_text())
    info["trainerSha256"] = compare_bank(report, android / "src/app/dist-trainer/trainer")
    sources = {IMAGE: folder / IMAGE, NOTICES: folder / NOTICES}
    for abi in ABIS:
        name = apk_name(info, abi)
        path = android / "signed" / name
        verify_apk(path, info, abi)
        compare_payload(build / f"app-{abi}-release-unsigned.apk", path)
        sources[name] = path
    info["sha256"] = {name: digest(path) for name, path in sources.items()}
    return info, sources


def validate_record(info, tag):
    base = identity(tag, info["target"], info["androidCommit"], info["desktopCommit"])
    names = {IMAGE, NOTICES, *(apk_name(base, abi) for abi in ABIS)}
    require(set(info["sha256"]) == names, "unexpected release files")
    for value in [info["trainerSha256"], *info["sha256"].values()]:
        require(re.fullmatch("[a-f0-9]{64}", value), "invalid SHA-256")
    require(
        info == {**base, "trainerSha256": info["trainerSha256"], "sha256": info["sha256"]},
        "inconsistent release metadata",
    )


def assets(info):
    manifest = encoded(info)
    hashes = {**info["sha256"], "release.json": hashlib.sha256(manifest).hexdigest()}
    sums = "".join(f"{h}  {name}\n" for name, h in sorted(hashes.items())).encode()
    return {"release.json": manifest, "SHA256SUMS": sums}


def verify_files(folder, info):
    extra = assets(info)
    require(
        {p.name for p in folder.iterdir()} == set(info["sha256"]) | set(extra),
        "unexpected or missing release assets",
    )
    for name, data in extra.items():
        path = folder / name
        require(not path.is_symlink() and path.read_bytes() == data, f"wrong {name}")
    for name, expected in info["sha256"].items():
        require(digest(folder / name) == expected, f"wrong SHA-256 for {name}")


def stage(folder, info, sources):
    folder.mkdir(parents=True, exist_ok=False)
    for name in info["sha256"]:
        shutil.copyfile(sources[name], folder / name)
    for name, data in assets(info).items():
        (folder / name).write_bytes(data)
    verify_files(folder, info)


def gh(*args):
    return run("gh", "release", *args, "--repo", REPO)


def verify_remote(info, notes, *, draft):
    tag = info["tag"]
    fields = "tagName,targetCommitish,name,isDraft,isPrerelease,body,assets,url,databaseId"
    release = json.loads(gh("view", tag, "--json", fields))
    require(
        release["tagName"] == tag
        and release["targetCommitish"] == info["target"]
        and release["isDraft"] is draft
        and release["isPrerelease"] is ("-rc." in tag)
        and release["name"] == f"Practice Exam and Trainer {tag}"
        and release["body"].strip() == notes.read_text().strip(),
        "remote release metadata or notes mismatch",
    )
    expected = set(info["sha256"]) | set(assets(info))
    require(
        sorted(row["name"] for row in release["assets"]) == sorted(expected),
        "remote asset list mismatch",
    )
    if not draft:
        actual = run("gh", "api", f"repos/{REPO}/commits/{tag}", "--jq", ".sha")
        require(actual == info["target"], "published tag moved")
    with tempfile.TemporaryDirectory() as folder:
        gh("download", tag, "--dir", folder)
        verify_files(Path(folder), info)
    print(f"Verified {release['url']}", flush=True)
    return release["databaseId"]


def check_destination(info):
    signing = json.loads((ROOT / SIGNING).read_text())
    require(
        info["versionCode"] >= signing["lastPublishedVersionCode"]
        and info["certificateSha256"] == signing["certificateSha256"],
        "stale Android version or certificate",
    )
    # A stable tag can promote the exact APKs from an RC, never new bytes under the same code.
    for path in RECORDS.glob("*.json"):
        if path.stem == info["tag"]:
            continue
        previous = json.loads(path.read_text())
        require(previous["versionCode"] <= info["versionCode"], "newer Android release exists")
        if previous["versionCode"] == info["versionCode"]:
            for abi in ABIS:
                name = apk_name(info, abi)
                require(
                    previous["sha256"].get(name) == info["sha256"][name],
                    "Android version code reused for different bytes",
                )
    refs = run(
        "git",
        "ls-remote",
        f"https://github.com/{REPO}.git",
        "refs/heads/main",
        f"refs/tags/{info['tag']}",
    )
    require(refs == info["target"] + "\trefs/heads/main", "target moved or tag already exists")
    return signing


def publish(info, notes):
    # Address only the verified draft. Never overwrite a release or move an existing tag.
    release_id = verify_remote(info, notes, draft=True)
    signing = check_destination(info)
    run(
        "gh",
        "api",
        "--method",
        "PATCH",
        f"repos/{REPO}/releases/{release_id}",
        "-F",
        "draft=false",
        "-f",
        "make_latest=" + ("false" if "-rc." in info["tag"] else "true"),
    )
    signing["lastPublishedVersionCode"] = info["versionCode"]
    (ROOT / SIGNING).write_text(json.dumps(signing, indent=2) + "\n")
    verify_remote(info, notes, draft=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["prepare", "check", "draft", "verify-draft", "publish", "verify"]
    )
    parser.add_argument("tag")
    parser.add_argument("--desktop", type=Path, help="desktop-linux.sh evidence directory")
    parser.add_argument("--android", type=Path, help="Android build cache with out, src and signed")
    parser.add_argument("--target", help="reviewed release commit (default HEAD)")
    parser.add_argument("--output", type=Path, help="new directory for the six assets")
    args = parser.parse_args()
    tag = args.tag
    validate_tag(tag)
    record = RECORDS / f"{tag}.json"
    notes = RECORDS / f"{tag}.md"
    require(notes.read_text().strip(), "empty release notes")
    if args.action == "prepare":
        require(
            args.desktop and args.android and args.output, "need --desktop, --android, --output"
        )
        target = args.target or run("git", "rev-parse", "HEAD")
        info, sources = qualify(tag, target, args.desktop.resolve(), args.android.resolve())
        validate_record(info, tag)
        if record.exists():
            require(record.read_bytes() == encoded(info), "existing release differs, use a new tag")
        stage(args.output, info, sources)
        if not record.exists():
            with record.open("xb") as stream:
                stream.write(encoded(info))
        print(f"Verified {args.output} against {record}")
        return

    info = json.loads(record.read_text())
    validate_record(info, tag)
    require(record.read_bytes() == encoded(info), "noncanonical release record")
    if args.action == "check":
        if args.output:
            verify_files(args.output, info)
        print(f"Verified {tag}")
        return
    if args.action == "publish":
        publish(info, notes)
        return
    if args.action == "draft":
        require(args.output, "need --output from prepare")
        folder = args.output.resolve()
        verify_files(folder, info)
        check_destination(info)
        for abi in ABIS:
            verify_apk(folder / apk_name(info, abi), info, abi)
        gh(
            "create",
            tag,
            "--draft",
            "--target",
            info["target"],
            "--title",
            f"Practice Exam and Trainer {tag}",
            "--notes-file",
            notes,
            *(["--prerelease"] if "-rc." in tag else []),
            *(folder / name for name in sorted(set(info["sha256"]) | set(assets(info)))),
        )
    verify_remote(info, notes, draft=args.action != "verify")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
    ) as exc:
        raise SystemExit(f"app release: {exc}") from exc
