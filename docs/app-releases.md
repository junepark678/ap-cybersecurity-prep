# Release Practice Exam and Trainer

[GitHub Releases](https://github.com/junepark678/ap-cybersecurity-prep/releases)
hosts the Linux AppImage and two Android APKs. For installation and updates,
see [the Trainer guide](trainer.md). The [print rehearsal](release-check.md)
builds a separate fixture ZIP. Never attach that ZIP to an app release.

## Verify a download

Download the desired file and `SHA256SUMS` to a new folder. On Linux run
`sha256sum --check --ignore-missing SHA256SUMS` there and look for the file
you downloaded followed by `OK`. Compare its digest with the corresponding
[release record](../release/apps/) in this repository. The checksums detect
changed bytes. They do not authenticate a publisher on their own.

For an APK, use Android SDK Build Tools to run
`apksigner verify --verbose --print-certs FILE.apk`. Compare the signer's
certificate SHA-256 digest with [the pinned fingerprint](../app/src-tauri/android-signing.json).
The AppImage has a checksum and no separate signing certificate.

## Prepare a candidate

Use a full checkout on the maintainer’s Linux workstation with Git, uv, Python
3.12, GitHub CLI, a JDK and Android SDK Build Tools 36.0.0. Keep the Android
key in the local keyring. GitHub Actions needs no signing key or write access.

1. Choose a reviewed commit on `main` with passing content and guard checks.
   Use `vX.Y.Z-rc.N` for a prerelease and `vX.Y.Z` for stable. The numeric
   version must match the app at each source commit. Increase the Android
   version code by building from a later commit. Never re-sign a published code.
2. Run the [desktop build, smoke and matrix](../app/scripts/desktop-ci/README.md)
   and save `tools/desktop-linux.sh evidence "$DESKTOP"`. Keep its entire
   output private. Run the [Android build and signing steps](android.md#build-and-sign)
   on a clean checkout. Preserve the Android cache with `out`, `src` and `signed`
   together until qualification is complete. Do not override `APCY_VERSION_CODE`.
3. Test an upgrade on an existing profile. Check progress, an open set, scratch
   work, the calculator, navigation, and the Syncthing round trip when storage
   changes. Review the bundled [notices](../NOTICE.md). Record what ran and
   any limitations in `release/apps/<tag>.md` with links pinned to the source.
4. From the repository root set the variables below. Use a new output folder
   outside the repository. The target is the exact current commit on remote
   `main`. For an unchanged platform you may reuse its accepted build from
   an ancestor after reviewing the intervening changes. The record names both
   actual build commits.

```bash
set -euo pipefail
git fetch origin main
target=$(git rev-parse origin/main)
tag=v0.1.0-rc.3  # example for the next candidate
out="$HOME/.cache/apcy-releases/$tag"
android=${APCY_ANDROID_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-android}
uv run --locked python -m apcy.app_release prepare "$tag" --target "$target" \
  --desktop "$DESKTOP" --android "$android" --output "$out"
uv run --locked python -m apcy.app_release check "$tag" --output "$out"
```

Review the generated JSON and the notes. Preparation runs the desktop intake,
compares the practice bank files, checks both APKs against the unsigned output,
and verifies the package, version, architecture and signature. The six staged
files are the AppImage, two APKs, desktop third-party notices, `release.json`
and `SHA256SUMS`. The JSON is also kept in Git. No logs, development packages,
profiles or signing material belong in the release.

## Draft and publish

Authenticate GitHub CLI as a maintainer. The first command creates a draft,
downloads it and checks the filenames, checksums, notes and target. Review the
draft on GitHub. The second command repeats that check without uploading.

```bash
uv run --locked python -m apcy.app_release draft "$tag" --output "$out"
uv run --locked python -m apcy.app_release verify-draft "$tag"
```

After approval, publish the verified draft. This creates the public tag.
An RC remains a prerelease and does not replace the latest stable release.

```bash
uv run --locked python -m apcy.app_release publish "$tag"
uv run --locked python -m apcy.app_release verify "$tag"
```

Publication checks the public tag and downloads the files again. Commit the
notes, JSON, updated `app/src-tauri/android-signing.json` and download links
together. The [read-only workflow](../.github/workflows/app-release.yml)
rechecks changed records. Run it manually with a published tag at any time.

If upload fails midway, inspect the unpublished draft and its files. Discard
only the incomplete draft before retrying. If publishing reports an error,
check GitHub first. If the tag is already public, run `verify`, reconcile the
Android version record and investigate any mismatch. Never move the tag or
replace a published installer. Mark a bad version in the release notes and
repository, and issue a new candidate with a higher Android code. Keep user
data in place during recovery.
