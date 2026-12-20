"""Check the names and obvious credential files in both candidate artifacts."""

import re
import stat
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from apcy import release_archive as archive

_DIRTY = {
    "audits",
    "discovery",
    "reference",
    "references",
    "credentials",
    ".aws",
    ".ssh",
}
_LOCAL_FILE = re.compile(
    r"(?:fx[-_]|(?:discovery|references?|audits?|scratchpad)(?:[._-]|$)|"
    r"(?:ced|ap-cybersecurity-ced)\.pdf$)",
    re.I,
)
_FIXTURE_ATTEMPT = re.compile(r"(?:^|[^a-z0-9])(?:fixtures?|attempts?)(?=$|[^a-z0-9])", re.I)
_CREDENTIAL_PATHS = (".docker/config.json", ".config/gh/hosts.yml")
_CREDENTIAL_FILE = re.compile(
    r"(?:\.env(?:rc|[._-]|$)|\.(?:netrc|npmrc|pypirc|git-credentials|kube)$|"
    r"(?:credentials?|secrets?|service[-_]account)(?:[._-]|$)|"
    r"id_(?:rsa|dsa|ecdsa|ed25519)(?:[._-]|$)|.*\.(?:key|p12|pfx|keytab)$)",
    re.I,
)
_CREDENTIAL = re.compile(
    rb"-----BEGIN (?:[A-Z0-9]+ ){0,4}PRIVATE KEY-----[\r\n]+[A-Za-z0-9+/]{32}"
    rb"|\b(?:gh[pousr]_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{22,255}"
    rb"|(?:AKIA|ASIA)[A-Z0-9]{16})\b"
)
_EXTRACTOR = Path(__file__).resolve().parents[2] / "app/scripts/extract-release-appimage.mjs"


def check_name(name: str) -> None:
    if any(("/" + name.casefold()).endswith("/" + suffix) for suffix in _CREDENTIAL_PATHS):
        raise ValueError("credential filename in release artifact")
    for part in name.split("/"):
        if _CREDENTIAL_FILE.match(part) or _CREDENTIAL.search(part.encode()):
            raise ValueError("credential filename in release artifact")
        if part.casefold() in _DIRTY or _LOCAL_FILE.match(part) or _FIXTURE_ATTEMPT.search(part):
            raise ValueError(f"forbidden release name: {name!r}")
    archive._safe_name(name)


def _check_credentials(path: Path) -> None:
    with path.open("rb") as stream:
        tail = b""
        while chunk := stream.read(1024 * 1024):
            data = tail + chunk
            if _CREDENTIAL.search(data):
                raise ValueError(f"credential material in release file {path.name!r}")
            tail = data[-512:]


def check_bundle_files(folder: Path, names: set[str]) -> None:
    for name in sorted(names):
        check_name(name)
        # Check the installer separately, including its unpacked files.
        if not name.endswith(".AppImage"):
            _check_credentials(folder / name)


def check_appimage_files(image: Path) -> None:
    archive._regular(image)
    _check_credentials(image)
    with TemporaryDirectory(prefix="apcy-candidate-") as temp:
        payload = Path(temp) / "payload"
        subprocess.run(["node", _EXTRACTOR, image, payload], check=True)
        if not (payload / "AppRun").is_file():
            raise ValueError("missing AppImage launcher")
        # Path.walk leaves symlinks in the file list and never descends into them.
        for directory, subdirs, files in payload.walk(on_error=_raise):
            for name in sorted(subdirs + files):
                path = directory / name
                check_name(path.relative_to(payload).as_posix())
                mode = path.lstat().st_mode
                if stat.S_ISREG(mode):
                    _check_credentials(path)
                elif stat.S_ISLNK(mode):
                    if not path.resolve(strict=True).is_relative_to(payload.resolve()):
                        raise ValueError(f"external link in AppImage: {name!r}")
                elif not stat.S_ISDIR(mode):
                    raise ValueError(f"unexpected file type in AppImage: {name!r}")


def _raise(error: OSError) -> None:
    raise error
