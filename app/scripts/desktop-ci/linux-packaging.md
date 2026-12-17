# Unmodified Ubuntu library bytes in the AppImage (#132)

[ADR 0002 section 8](../../../docs/decisions/0002-tauri-desktop-shell.md#8-build-and-ci)
permits *unmodified* LGPL system libraries in the AppImage. The
[Linux package review](../native-inventory-linux/README.md) found that all
172 Ubuntu ELF files in the Tauri AppImage differ from the installed bytes.
[linux-library-bytes.mjs](linux-library-bytes.mjs) is a tested post-bundle
step that ships every Ubuntu file with the exact bytes of its archive package
and still runs on a host without WebKitGTK. It is not wired into the workflow,
policy or review record yet. Nothing here approves a component. The inventory
continues to block the AppImage until the parent change updates those records
(see [Integration](#integration)).

## Why the bytes changed

| Cause | Source | Files |
| --- | --- | --- |
| linuxdeploy `07333c6` sets RUNPATH `$ORIGIN` with patchelf on every ELF it deploys, which also rewrites the file layout (3.5 KB to 550 KB larger). | The bundler's linuxdeploy AppImage | All 172 |
| The bundler's embedded GTK plugin runs `sed -i -e "s\|/usr\|././\|g"` on every `libwebkit*` file. It then relies on AppRun changing into `usr/`. | [`linuxdeploy-plugin-gtk.sh` line 400](https://github.com/tauri-apps/tauri/blob/e8a798648533627cda58889c09ec970a47e56dc8/crates/tauri-bundler/src/bundle/linux/appimage/linuxdeploy-plugin-gtk.sh) in tauri-bundler 2.11.1 (crate SHA-256 `baa88c34…`) | `libwebkit2gtk-4.1.so.0` |

Undoing the RUNPATH change alone is easy because AppImageKit's `AppRun.c`
(`5735cc5`, lines 174–175) already puts `$APPDIR/usr/lib` and
`$APPDIR/usr/lib/x86_64-linux-gnu` on `LD_LIBRARY_PATH`. Undoing the WebKit
`sed` is not. Ubuntu's WebKitGTK 2.50.4 is a release build. In
[`ProcessExecutablePathGLib.cpp`](https://github.com/WebKit/WebKit/blob/webkitgtk-2.50.4/Source/WebKit/Shared/glib/ProcessExecutablePathGLib.cpp)
only `ENABLE(DEVELOPER_MODE)` reads `WEBKIT_EXEC_PATH`. The shipped library
does not contain that string. It always spawns
`/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/WebKit{Web,Network}Process` and
loads the injected bundle from the same directory. With unmodified bytes and
nothing else, the bare-host control below aborts with `Unable to spawn a new
child process … WebKitNetworkProcess (No such file or directory)`. On a host
that has WebKitGTK, it would silently run that host's helpers. No environment
variable, AppRun hook or file layout avoids this, and the generated `AppRun`
sources only `linuxdeploy-plugin-gtk.sh` by name and is pinned.

## What the step does

Run it on the Ubuntu build host after `tauri build`. It takes the AppDir
the bundler leaves next to the AppImage:

```sh
node scripts/desktop-ci/linux-library-bytes.mjs \
  --appdir "src-tauri/target/release/bundle/appimage/Practice Exam.AppDir" \
  --appimage "src-tauri/target/release/bundle/appimage/Practice Exam_0.1.0_amd64.AppImage" \
  --output <new AppImage> --report <json> --work <empty dir> [--debs <cache dir>] [--keep-tiff]
```

1. **Proves the inputs.** The bundler's own image must carry the digest that
   the port of appimagetool's `appimage_type2_digest_md5` computes. That port
   copies its reuse of one 4096-byte buffer, so skipped sections and the last
   chunk keep stale bytes. The runtime prefix with a zero `.digest_md5`
   must match the pin in `appimage-review.json` (944632 bytes,
   `617aa773…`). Its signature sections must be empty.
2. **Classifies every entry without following links.** Each regular file is
   one of three things. It can be the application's own (an explicit list:
   AppRun, AppRun.wrapped, the GTK hook, the binary, `usr/lib/Practice Exam/`,
   the desktop file, icons and `usr/share/doc/practice-exam/`). It can be one of
   four generated caches (`loaders.cache`, `immodules.cache`,
   `giomodule.cache`, `gschemas.compiled`). Otherwise it must map to exactly one
   installed package member: `usr/lib/X` maps to `/usr/lib/x86_64-linux-gnu/X`
   or `/usr/lib/X` and everything else to `/X`. The path is resolved with
   realpath and matched against the dpkg file lists, including the `/lib`
   alias of merged `/usr`. An unowned file, two possible sources, a special
   file or an unsafe name fails the run.
3. **Proves the bytes against the archive.** It fetches each owning package
   at its installed version with `apt-get download`, or takes it from
   `--debs`. The `.deb` SHA-256 must appear in `apt-cache show` for that exact
   package, version and architecture. Its control fields must match. Each
   member is read from a `dpkg-deb -x` extraction and must be a regular file
   that stays inside it. The installed copy must equal the member. The AppDir
   copy must either equal it or be an ELF with the same GNU build ID. Any
   other difference fails. Nothing is written until every file has passed.
   Then the member bytes and mode replace each rewritten file.
4. **Omits the TIFF loader** unless `--keep-tiff` is passed (see
   [jbigkit](#jbigkit)). It removes the loader, its `usr/lib` link and the
   libraries only it needs, found by `DT_NEEDED` closure. Their copyright files
   go too when the package has nothing else in the tree. The one
   `loaders.cache` block that names the loader is dropped. The run fails if
   the closure would remove a package other than `libtiff5`, `libjbig0` or
   `libdeflate0`, or if any remaining ELF still needs a removed library. It
   also fails if any `libjbig0` file remains. All checks run before deletion.
5. **Checks links.** Every link must be relative and resolve to a regular file
   inside the tree through real directories, within eight hops.
6. **Adds the WebKit path redirect** (`usr/lib/libapcy-webkit-paths.so`,
   [below](#webkit-path-redirect)). The step first confirms that the unmodified
   `libwebkit2gtk-4.1.so.0` still names
   `/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1` and its `injected-bundle/`
   directory, and that all three helpers are in the AppDir. It then adds
   the redirect as the first `DT_NEEDED` entry of `usr/bin/practice-exam`. That
   binary already carries linuxdeploy's RUNPATH and is the only ELF changed.
7. **Repacks and reopens.** It runs `mksquashfs` with appimagetool's options
   (`-comp zstd -root-owned -noappend -b 128K -mkfs-time 0`) and joins the
   result to the reviewed runtime prefix. It embeds the digest and extracts
   the image again with `unsquashfs`. That tree must match the AppDir in
   entries, link targets, bytes and execute bits, and every package file must
   keep its proved SHA-256. Only then are `--output` and `--report` created.
   Neither may exist beforehand. The report lists every package file with its
   package, version, member path, `.deb` name and SHA-256, and whether it was
   unchanged or restored. It also lists removed, own, generated and link
   entries, the redirect and the image hashes.

The output is not byte-for-byte reproducible across runs because SquashFS
keeps the copied files' modification times. The redirect build is
reproducible (`ffcd1039…` in both runs).

## WebKit path redirect

This is project code, MIT, generated from `shimSource` and compiled with
`cc -O2 -Wall -Wextra -Werror -shared -fPIC -s`. It links only to libc. It
interposes `posix_spawn`, `posix_spawnp`, `execve`, `execv` and `dlopen`:

- Only paths under `/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/` (with the
  slash) are rewritten, to the same path under the AppDir. The AppDir is found
  from the library's own location (`dladdr` + `realpath`), not from
  `APPDIR`, so extracted trees and paths with spaces work.
- If the AppDir copy is missing, the call fails with `ENOENT`. It never falls
  back to the host.
- Only a redirected helper gets `LD_PRELOAD=libapcy-webkit-paths.so`, by name.
  It resolves through the AppDir library path that AppRun sets, which lets the
  WebProcess load the AppDir injected bundle. The main process and anything
  else it spawns get no `LD_PRELOAD`. They inherit AppRun's
  `LD_LIBRARY_PATH` exactly as before.
- `dlopen` calls the next definition from inside the library. A relative name
  therefore no longer sees its real caller's RUNPATH. After restoration the
  only RUNPATH left is the application's own `$ORIGIN/../lib`, which equals an
  `LD_LIBRARY_PATH` entry.

Moving this into the application binary would need Rust changes. Those, and
where the C source should live, are for the parent change to decide.

## jbigkit

`libjbig.so.0` (jbigkit 2.1, `Files: *` GPL-2+) is in the AppImage only by
this path:
`libpixbufloader-tiff.so` → `libtiff.so.5` → `libjbig.so.0`. In the Jammy
AppDir only `libtiff.so.5` lists `libjbig.so.0` in `DT_NEEDED`, and only the
TIFF loader lists `libtiff.so.5`. No other shared object names either library
as a string, so nothing loads them with `dlopen`. Only libtiff needs
`libdeflate.so.0`.

TIFF is optional for this application:

- WebKitGTK decodes web content itself. On GTK its decode list has no TIFF;
  in [`MIMETypeRegistry.cpp`](https://github.com/WebKit/WebKit/blob/webkitgtk-2.50.4/Source/WebCore/platform/MIMETypeRegistry.cpp)
  TIFF is `USE(CG)` only. The GTK encode list names `image/tiff`. However,
  2.50 encodes through Skia, which handles only PNG, JPEG and WebP
  ([`ImageBufferUtilitiesSkia.cpp`](https://github.com/WebKit/WebKit/blob/webkitgtk-2.50.4/Source/WebCore/platform/graphics/skia/ImageBufferUtilitiesSkia.cpp)).
  Neither path uses the GdkPixbuf loader.
- The application source has no canvas encoding, clipboard image API, image
  MIME handling or TIFF asset. GTK's own images (theme icons, window icon) are
  PNG and SVG, whose loaders stay.
- What is lost is GdkPixbuf decoding a TIFF, for example a TIFF-only image
  on the clipboard handed to a GTK widget. The application never asks for one.
- The release screen rendered pixel-identically with and without the loader
  (ImageMagick AE 0 against the bundler's image on the same host).

Removing the loader also removes libtiff 4.3.0 and libdeflate from the image.

## Evidence

Local rootless Podman. The build image used `ubuntu:22.04` with the
workflow's package list, Node 26.15.0, pnpm 12.29.0, Rust 1.100.1, WebKitGTK
2.50.4-0ubuntu0.22.04.1, libtiff5 4.3.0-6ubuntu0.15 and libjbig0
2.1-3.1ubuntu0.22.04.1. It built `e5bb1f5` with `pnpm desktop:build`. The
bundler's image (`a0a45c11…`) carried its digest `3e99afbc…`, which the
digest port reproduced. The step produced `aed73b08…` (digest `3c87caa0…`).
That image held 345 package files from 126 verified `.deb` files: 168
restored and 177 unchanged. Eight entries were removed and four caches
generated. An independent pass with `unsquashfs`, `dpkg-deb --fsys-tarfile`,
`tar` and `sha256sum` found 345 of 345 identical. It also found no `././` in
libwebkit, no TIFF or jbig file, and RUNPATH only on `usr/bin/practice-exam`.
The runtime still reports offset 944632.

| Run | Host | Result |
| --- | --- | --- |
| Release launch check (`release.mjs` `launch`, `tauri-driver` 2.2.0, `WebKitWebDriver`) on the extracted image | Jammy build image under `xvfb-run` | Passed. Title, `tauri://localhost`, empty catalogue, 0 items and the three expected lines |
| AppImage, `APPIMAGE_EXTRACT_AND_RUN=1` | `ubuntu:22.04` without any WebKitGTK, JavaScriptCore or GTK package or file | Up after 12 s, expected screen rendered. Main process, both helpers and the injected bundle all come from the AppDir. Helpers alone have the preload |
| Same | `debian:bookworm-slim`, same exclusions | Same. Screen differs from Jammy by about 4 pixels of font rendering |
| `--appimage-extract` into `/tmp/dir with space`, run AppRun | Bare Jammy | Same, helpers from `/tmp/dir with space/squashfs-root/…` |
| Control: restored bytes without the redirect | Bare Jammy | Aborts: cannot spawn `/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/WebKitNetworkProcess` |
| Control: redirect present, AppDir `WebKitNetworkProcess` deleted | Jammy **with** host WebKitGTK 2.50.4 | Aborts with the same error and never runs the host helper |
| Bundler's original image | Bare Jammy | Runs (the `sed` approach) |
| Step input: extra unowned `usr/lib/libmystery.so.1` | Jammy | `no installed package provides`, no output |
| Step input: host `libXau.so.6.0.0` edited after installation | Jammy | `installed … differs from libxau6:amd64`, no output |
| Step input: cached `libxau6` `.deb` with one byte appended | Jammy | `SHA-256 … is not in the apt index`, no output |

The bare test hosts needed only ordinary host libraries that linuxdeploy
excludes (glibc, `libstdc++`, X11/xcb, GL/EGL/GLES via libglvnd and Mesa,
fontconfig, freetype, harfbuzz, fribidi, expat, gmp, gpg-error, com_err,
zlib and Wayland client).

The existing inventory on the new image (`native-inventory.mjs --format
appimage`) failed as expected with 692 problems. The 346 changed `usr/lib` pins
cover the 168 restored libraries, `loaders.cache` and the removed TIFF stack,
each in both trees. There are 6 missing removed copyright files and 338
unreviewed binaries: the 168 restored libraries and the redirect, in both
trees. The two existing pending-review findings remain. The no-Python scanner
passed on the native binary.

Unit tests (`node --test scripts/desktop-ci/linux-library-bytes.test.mjs`)
use synthetic ELF files and a package database held in memory. They cover the
restore path, every fail-closed case above, link rules, the TIFF omission and
its refusals, cache editing, the digest port, runtime pinning, and the
redirect compiled with the local C compiler. Three mutations of the redirect
(host fallback, missing trailing slash, no preload) each fail the last test.

## Integration

These belong to the parent change.

- **Workflow.** The step runs after `pnpm desktop:build` on ubuntu-22.04,
  replaces the bundled AppImage before `bundles.mjs verify` and uploads the
  report with the evidence. It needs `apt-get update` to have run, network
  access to the Ubuntu archive (126 packages, about 69 MB; cache them with
  `--debs`), `cc`, `patchelf` and `squashfs-tools`, all already in the job.
- **Review record and policy.** The Ubuntu file pins in `appimage-review.json`
  become the `.deb` member hashes in the report. The record drops `libtiff5`,
  `libjbig0` and `libdeflate0`, takes the new `loaders.cache` hash, adds the
  redirect as an MIT project component and notes the binary's new
  `DT_NEEDED`. The README rows for "Ubuntu packages" and "jbigkit" change
  accordingly. Licence, source and approval decisions remain open.
- **Updates.** A new WebKitGTK must still name the same directory, or the step
  fails. A new TIFF dependency outside the reviewed stack also fails the step.
