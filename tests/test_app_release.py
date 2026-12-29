"""Public app releases must never pick up the rest of a private build directory."""

import json
import shutil
import zipfile
from pathlib import Path
from unittest.mock import Mock

import pytest
from apcy import app_release as release


@pytest.fixture
def candidate(tmp_path):
    info = json.loads((release.RECORDS / "v0.1.0-rc.1.json").read_text())
    sources = {}
    for name in info["sha256"]:
        path = tmp_path / name
        path.write_text(name)
        sources[name] = path
        info["sha256"][name] = release.digest(path)
    folder = tmp_path / "stage"
    (tmp_path / "private.log").write_text("private")
    release.stage(folder, info, sources)
    return info, folder


@pytest.mark.parametrize("tag", ["../main", "v0.1", "v1.0.0-rc.0", "v1.0.0+build", "--draft"])
def test_bad_tags(tag):
    with pytest.raises(ValueError):
        release.validate_tag(tag)


@pytest.mark.parametrize("damage", ["extra", "missing", "changed", "link", "manifest", "sums"])
def test_verify_files_rejects_damage(candidate, damage):
    info, folder = candidate
    assert len(list(folder.iterdir())) == 6
    image = folder / release.IMAGE
    if damage == "extra":
        (folder / "private.log").touch()
    if damage == "missing":
        image.unlink()
    if damage == "changed":
        image.write_text("new")
    if damage == "link":
        image.unlink()
        image.symlink_to(folder.parent / image.name)
    if damage == "manifest":
        (folder / "release.json").write_text("{}")
    if damage == "sums":
        (folder / "SHA256SUMS").write_text("")
    with pytest.raises(ValueError):
        release.verify_files(folder, info)


def test_reject_unexpected_release_path(candidate, monkeypatch):
    info, _ = candidate
    base = {k: v for k, v in info.items() if k not in {"trainerSha256", "sha256"}}
    monkeypatch.setattr(release, "identity", lambda *args: base)
    release.validate_record(info, info["tag"])
    info["sha256"]["../debug.apk"] = "a" * 64
    with pytest.raises(ValueError, match="unexpected release files"):
        release.validate_record(info, info["tag"])


def test_signed_payload(tmp_path):
    for name, payload in [("unsigned", b"abc"), ("signed", b"abc"), ("other", b"abd")]:
        with zipfile.ZipFile(tmp_path / name, "w") as archive:
            archive.writestr("classes.dex", payload)
    release.compare_payload(tmp_path / "unsigned", tmp_path / "signed")
    with pytest.raises(ValueError, match="payload"):
        release.compare_payload(tmp_path / "unsigned", tmp_path / "other")


@pytest.mark.parametrize("change", ["signer", "v3", "abi", "debug", "code", "package", "ok"])
def test_apk_checks(change, candidate, monkeypatch):
    info, folder = candidate
    signer = "a" * 64 if change == "signer" else info["certificateSha256"]
    signatures = (
        "Verified using v2 scheme: true\nVerified using v3 scheme: true\n"
        f"Signer #1 certificate SHA-256 digest: {signer}"
    )
    badging = (
        f"package: name='dev.apcyprep.practice' versionCode='{info['versionCode']}' "
        "versionName='0.1.0'\nnative-code: 'arm64-v8a'"
    )
    if change == "v3":
        signatures = signatures.replace("v3 scheme: true", "v3 scheme: false")
    if change == "debug":
        badging += "\napplication-debuggable"
    if change == "abi":
        badging = badging.replace("arm64-v8a", "x86_64")
    if change == "code":
        badging = badging.replace(str(info["versionCode"]), "1")
    if change == "package":
        badging = badging.replace("practice", "test")
    monkeypatch.setattr(release, "run", Mock(side_effect=[signatures, badging]))
    path = folder / release.apk_name(info, "arm64")
    if change == "ok":
        release.verify_apk(path, info, "arm64")
    else:
        with pytest.raises(ValueError):
            release.verify_apk(path, info, "arm64")


@pytest.mark.parametrize("fault", ["extra", "tag", "body", "prerelease", "target", "bytes", "ok"])
def test_draft_download(candidate, monkeypatch, fault):
    info, folder = candidate
    tag = info["tag"]
    notes = release.RECORDS / f"{tag}.md"
    metadata = dict(
        tagName=tag,
        targetCommitish=info["target"],
        isDraft=True,
        databaseId=42,
        isPrerelease=True,
        name=f"Practice Exam and Trainer {tag}",
        url="draft",
        body=notes.read_text(),
        assets=[{"name": p.name} for p in folder.iterdir()],
    )
    if fault == "extra":
        metadata["assets"].append({"name": "private.log"})
    if fault == "bytes":
        (folder / release.IMAGE).write_text("different")
    if fault == "tag":
        metadata["tagName"] = "v0.1.0"
    if fault == "prerelease":
        metadata["isPrerelease"] = False
    if fault == "body":
        metadata["body"] = "unexpected"
    if fault == "target":
        metadata["targetCommitish"] = "main"

    def fake_gh(command, requested_tag, flag, destination):
        assert requested_tag == tag
        if command == "view":
            return json.dumps(metadata)
        assert command == "download" and flag == "--dir"
        shutil.copytree(folder, destination, dirs_exist_ok=True)

    monkeypatch.setattr(release, "gh", fake_gh)
    if fault == "ok":
        assert release.verify_remote(info, notes, draft=True) == 42
    else:
        with pytest.raises(ValueError):
            release.verify_remote(info, notes, draft=True)


@pytest.mark.parametrize("fault", ["draft", "target", "tag", "downgrade", "ok"])
def test_publish(candidate, monkeypatch, fault):
    info, folder = candidate
    root = folder.parent
    monkeypatch.setattr(release, "ROOT", root)
    monkeypatch.setattr(release, "RECORDS", root / "records")
    signing = root / release.SIGNING
    signing.parent.mkdir(parents=True)
    code = info["versionCode"] + (1 if fault == "downgrade" else -1)
    signing.write_text(
        json.dumps(dict(lastPublishedVersionCode=code, certificateSha256=info["certificateSha256"]))
    )
    verify = Mock(return_value=42, side_effect=ValueError if fault == "draft" else None)
    monkeypatch.setattr(release, "verify_remote", verify)
    refs = info["target"] + "\trefs/heads/main"
    if fault == "target":
        refs = "b" * 40 + "\trefs/heads/main"
    if fault == "tag":
        refs += "\n" + info["target"] + "\trefs/tags/" + info["tag"]
    run = Mock(return_value=refs)
    monkeypatch.setattr(release, "run", run)
    if fault == "ok":
        release.publish(info, Path("notes"))
        assert run.call_args.args[4].endswith("/releases/42")
        assert "draft=false" in run.call_args.args and "make_latest=false" in run.call_args.args
        assert [call.kwargs["draft"] for call in verify.call_args_list] == [True, False]
        assert json.loads(signing.read_text())["lastPublishedVersionCode"] == info["versionCode"]
    else:
        with pytest.raises(ValueError):
            release.publish(info, Path("notes"))
        assert not any("PATCH" in call.args for call in run.call_args_list)
        assert json.loads(signing.read_text())["lastPublishedVersionCode"] == code


def test_cannot_replace_a_published_apk(candidate, monkeypatch):
    info, folder = candidate
    root = folder.parent
    monkeypatch.setattr(release, "ROOT", root)
    monkeypatch.setattr(release, "RECORDS", root / "records")
    release.RECORDS.mkdir()
    signing = root / release.SIGNING
    signing.parent.mkdir(parents=True)
    signing.write_text(
        json.dumps(
            dict(
                lastPublishedVersionCode=info["versionCode"],
                certificateSha256=info["certificateSha256"],
            )
        )
    )
    (release.RECORDS / "v0.1.0-rc.1.json").write_bytes(release.encoded(info))
    info["tag"] = "v0.1.0"
    monkeypatch.setattr(release, "run", Mock(return_value=info["target"] + "\trefs/heads/main"))
    release.check_destination(info)
    info["sha256"][release.apk_name(info, "arm64")] = "1" * 64
    with pytest.raises(ValueError, match="different bytes"):
        release.check_destination(info)
