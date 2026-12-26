# Alpine AppImage build and verification

Build on a Linux x86-64 machine with rootless Podman, Git and GNU coreutils.
Set `APCY_DESKTOP_INPUTS` to the project-maintained input snapshot directory
and `APCY_DESKTOP_INPUTS_SHA256` to the recorded digest of its
`SHA256SUMS` file. Keep that digest separately from the restored directory.
The build verifies the exact input file set and bytes before Podman loads
the saved images or either dependency manager runs.

The controlled snapshot contains these inputs.

| Path | Contents |
|---|---|
| `images/` | OCI archives and full image IDs for `alpine`, `web`, `ubuntu2204`, `debian12`, `fedora45`, `alpine325` and `fedora45-plasma` |
| `images/alpine.ref`, `images/web.recipe` | Alpine base digest and SHA-256 of `Containerfile.web` |
| `apk-cache/` | Signed APK indexes and every cached package in `apk.lock` |
| `pnpm-store/`, `pnpm-cache/` | Frozen web dependency store and offline lockfile metadata |
| `cargo-registry/` | Cargo's offline registry cache, index and sources |
| `tools/` | Pinned `runtime-x86_64` and Node binary for the launch hosts |

Use `podman save --format oci-archive` for the image archives and
`podman image inspect --format '{{.ID}}'` for their adjacent `.id` files.
The base and web image recipes pin their upstream images by digest.
The clean test host recipes are under `matrix/`. Keep the APK archives and
signed indexes from the same resolution. Fill the pnpm store and lockfile
metadata with the pinned web image and a frozen install, and use
`cargo fetch --locked` in the Alpine build image to fill the Cargo registry.
Store the tools and snapshot alongside the reviewed lock. Leave generated
pnpm project symlinks and cache lock files out of the snapshot.
Generate the manifest from the snapshot directory.

```sh
find images/* apk-cache/* tools/* pnpm-store pnpm-cache cargo-registry -type f -print0 \
  | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS
sha256sum SHA256SUMS
```

Back up the exact inputs before deleting a previous snapshot. Alpine mirrors
may replace old APK revisions. `tools/desktop-linux.sh relock` uses the
verified base and a scratch copy of the kept cache to resolve a new lock
against the mirrors. Review the diff and keep the refreshed cache and its
new manifest before building with the new lock.

## Local commands

| Command from the repository root | Result |
|---|---|
| `tools/desktop-linux.sh` | Build both AppImages offline, validate notices and payloads, run the launch matrix, and print both SHA-256 lines |
| `tools/desktop-linux.sh evidence "$DESKTOP"` | Stage the release intake from the clean checkout, sealed release AppImage and matching Fedora matrix capture |
| `tools/desktop-linux.sh smoke` | Run the 46 development smoke checks on the extracted fixture AppImage under Xvfb and D-Bus |
| `tools/desktop-linux.sh test` | Run the C relocation and locked Rust tests inside Alpine after the build |
| `tools/desktop-linux.sh repro` | Build the development AppImage twice and compare its bytes |
| `tools/desktop-linux.sh release` | Build the release AppImage, as invoked by `pnpm desktop:build` |

`APCY_DESKTOP_CACHE` controls the output and working directory. It defaults to
`${XDG_CACHE_HOME:-$HOME/.cache}/apcy-desktop-linux`. AppImages are in `out/` and
runs keep distinct evidence directories under `matrix/` and `smoke/`.
`HOSTS` and `CONTENTS` select individual matrix rows for diagnosis. The
default gate includes Plasma with a local DRM render node, and X11 launches
from extracted AppDirs with spaces and tabs. Those launches also verify that
AppRun refuses paths containing a colon or newline. `APCY_DESKTOP_MATRIX`
selects an earlier matrix directory for release intake. The evidence command
uses Node, `readelf` and `unsquashfs` on the local machine. Set
`APCY_DESKTOP_TEST_CACHE` to this build cache when running
`uv run pytest tests/test_release_desktop.py` to exercise the real output. The optional
hosted job sets `APCY_SKIP_PLASMA_WITHOUT_DRM=1`. When adding real exams,
prepare the reviewed print inventories and have the locked `uv` compiler
environment available offline on the build host. The compiler runs before
the frozen Node stage emits the release assets.

## AppDir

Cargo embeds the web output. AppRun starts the executable using the bundled
musl loader and rewrites WebKit's helper and module paths. Alpine-owned
files keep their package bytes. The build verifies APK ownership and file
checksums, the internal dependency closure with a negative control, and
the known RUNPATH entries. The SPDX gate and locked Rust notice gate run
before sealing the AppDir. Tests, the test driver and build tools remain
outside the AppImage.

CPU painting disables compositing and DMA-BUF. WebKit still links EGL and GL,
which link Mesa's driver and LLVM, 236 MB that nothing runs: the build ships a
stand-in for `libgallium` in their place, and the web view offers no WebGL.
The [ADR amendment](../../../docs/decisions/0002-tauri-desktop-shell.md#amendment-2026-12-20-linux-only-alpine-appimage)
records the runtime trade-offs and remaining release trials.
