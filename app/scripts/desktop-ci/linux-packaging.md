# Unmodified Ubuntu library bytes in the AppImage (#132)

[ADR 0002 section 8](../../../docs/decisions/0002-tauri-desktop-shell.md#8-build-and-ci)
permits *unmodified* LGPL system libraries in the AppImage. The
[Linux package review](../native-inventory-linux/README.md) found that all
172 Ubuntu ELF files in the Tauri AppImage differ from the installed bytes.
[linux-library-bytes.mjs](linux-library-bytes.mjs) is a tested post-bundle
step that ships every Ubuntu file with the exact bytes of its archive package
and still runs on a host without WebKitGTK. It is not wired into the workflow,
policy or review record yet, and it fails on the committed review record
until that record lists one missing package (see [Evidence](#evidence)).
Nothing here approves a component. The inventory continues to block the
AppImage until the parent change updates those records (see
[Integration](#integration)).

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
nothing else, a host without WebKitGTK aborts with `Unable to spawn a new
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
  --output <new AppImage> --report <json> --work <empty dir> \
  [--debs <.deb cache>] [--indexes <index cache>] [--keep-tiff]
```

1. **Proves the inputs.** The bundler's own image must carry the digest that
   the port of appimagetool's `appimage_type2_digest_md5` computes. That port
   copies its reuse of one 4096-byte buffer, so skipped sections and the last
   chunk keep stale bytes. The runtime prefix with a zero `.digest_md5`
   must match the pin in `appimage-review.json` (944632 bytes,
   `617aa773…`). Its signature sections must be empty. The packaged
   `usr/share/doc/practice-exam/SOURCES.json` must be a regular file with the
   same bytes as `appimage-review.json`.
2. **Checks links and caches before anything else.** The tree is walked
   without following links. Every link must be relative and resolve to a
   regular file inside the tree through real directories, within eight hops.
   The four generated caches (`loaders.cache`, `immodules.cache`,
   `giomodule.cache`, `gschemas.compiled`) must be regular files, and
   `loaders.cache` must exist when the TIFF loader is omitted. Any failure
   here stops the run before a file is read through a link, fetched or written.
3. **Classifies every regular file.** It can be the application's own (an
   explicit list: AppRun, AppRun.wrapped, the GTK hook, the binary,
   `usr/lib/Practice Exam/`, the desktop file, icons and
   `usr/share/doc/practice-exam/`), a generated cache, or exactly one
   installed package member: `usr/lib/X` maps to `/usr/lib/x86_64-linux-gnu/X`
   or `/usr/lib/X` and everything else to `/X`. The path is resolved with
   realpath and matched against the dpkg file lists, including the `/lib`
   alias of merged `/usr`. Only `AppRun.wrapped` and `usr/bin/practice-exam`
   may be ELF among the own files. An ELF anywhere else in the application's
   resources, or a generated cache that is an ELF, fails the run, as does an
   unowned file, two possible sources, a special file or an unsafe name.
4. **Binds every package to signed Ubuntu indexes.** For the host's codename
   (`jammy`) and its `-updates` and `-security` pockets, it fetches `InRelease`
   from `archive.ubuntu.com` (or reuses `--indexes`). Each is checked with
   `gpgv` against `/usr/share/keyrings/ubuntu-archive-keyring.gpg`, and a
   `VALIDSIG` from the pinned Ubuntu Archive Automatic Signing Key (2018,
   `F6ECB376…991BC93C`) is required. Only the text gpgv reports as signed is
   parsed. Origin, Label, Suite and Codename must match. The `Packages.gz` and
   `Sources.gz` of `main`, `restricted`, `universe` and `multiverse` are
   fetched by hash and must match the signed SHA-256 and size. Cached copies
   are checked the same way and fetched again on any mismatch.
5. **Plans the TIFF omission** unless `--keep-tiff` is passed (see
   [jbigkit](#jbigkit)). From the bundler's bytes it takes the loader, its
   `usr/lib` link and the libraries only it needs (`DT_NEEDED` closure), and
   their copyright files when the package has nothing else in the tree. The
   plan fails if it would remove a package other than `libtiff5`, `libjbig0`
   or `libdeflate0`, if any remaining ELF needs a removed file name or soname,
   or if any `libjbig0` file remains. Those packages are never fetched.
6. **Proves the bytes against the archive.** Each remaining owning package is
   fetched at its installed version with `apt-get download`, or taken from
   `--debs`. Whatever fetched it, the `.deb` SHA-256 and size must appear in a
   signed `Packages` index for that exact name, version and architecture. Its
   source package and version from that entry must have exactly one `.dsc` in
   the signed `Sources` indexes. Its control fields must match. Each member is
   read from a `dpkg-deb -x` extraction and must be a regular file that stays
   inside it. The installed copy must equal the member. The AppDir copy must
   either equal it or be an ELF with the same GNU build ID.
7. **Rechecks the omission on the shipped bytes.** A restored library can
   have different `DT_NEEDED` entries from linuxdeploy's copy with the same
   build ID. The plan is recomputed on the package bytes and must remove
   exactly the same files, and no kept ELF may need a removed library. Only
   then does anything change: the member bytes and mode replace each rewritten
   file by rename, the omitted files and links go and the one `loaders.cache`
   block is dropped. The changed tree is then audited against the report.
   Every entry must be accounted for exactly once, links must match, package
   files must have their proved bytes, nothing removed may remain and no ELF
   may be unreviewed.
8. **Reconciles the report with the source manifest.** Every package file
   must be listed in `SOURCES.json` under the source package and version from
   the signed index, with that binary package, and the manifest's `.dsc` URL
   and SHA-256 must be the signed ones. The manifest's file pins must equal the
   bundler's bytes. Every manifest file must be in the image unless the
   omission removed it. The common licence texts must match their pins.
9. **Adds the WebKit path redirect** (`usr/lib/libapcy-webkit-paths.so`,
   [below](#webkit-path-redirect)). The step first confirms that the unmodified
   `libwebkit2gtk-4.1.so.0` still names
   `/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1` and its `injected-bundle/`
   directory, and that all three helpers are in the AppDir. It then adds
   the redirect as the first `DT_NEEDED` entry of `usr/bin/practice-exam`. That
   binary already carries linuxdeploy's RUNPATH and is the only ELF changed.
10. **Repacks and reopens.** It runs `mksquashfs` with appimagetool's options
   (`-comp zstd -root-owned -noappend -b 128K -mkfs-time 0`) and joins the
   result to the reviewed runtime prefix. It embeds the digest and extracts
   the image again with `unsquashfs`. That tree must match the AppDir in
   entries, link targets, bytes and execute bits and pass the same audit, with
   the redirect as the one added ELF. Only then are `--output` and `--report`
   created. Neither may exist beforehand. The report lists every package file
   with its package, version, member path, `.deb` name and SHA-256, the
   bundler's SHA-256, whether it was unchanged or restored, and its suite,
   component, pool path, source package and signed `.dsc`. It also lists
   removed, own, generated and link entries, the signed index dates, the
   redirect and the image hashes.

The output is not byte-for-byte reproducible across runs because SquashFS
keeps the copied files' modification times.

## WebKit path redirect

This is project code, MIT, in [`apcy-webkit-paths.c`](apcy-webkit-paths.c),
compiled with `cc -O2 -Wall -Wextra -Werror -shared -fPIC -pthread -s`. It
links only to libc. It interposes `posix_spawn`, `posix_spawnp`, `execve`,
`execv`, `execvp`, `execvpe` and `dlopen`:

- Only paths under `/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/` (with the
  slash) are rewritten, to the same path under the AppDir. A path with an
  empty, `.` or `..` component is refused. The AppDir is found from the
  library's own location (`dladdr` + `realpath`), not from `APPDIR`.
- If the AppDir copy is missing, a spawn or exec fails with `ENOENT` and a
  line on stderr. It never falls back to the host. A refused `dlopen` still
  goes through the real `dlopen` with the AppDir path, so it returns `NULL`
  with a real `dlerror()` (`…: cannot open shared object file: No such file or
  directory`) and never opens the host module.
- Only a redirected helper gets `LD_PRELOAD`, set to the library's absolute
  path and replacing any inherited value. The helper therefore loads this
  copy without any library search path, even from an empty environment. The
  main process loads it by `DT_NEEDED` and has no `LD_PRELOAD`. Anything else
  it spawns gets its environment unchanged.
- `LD_PRELOAD` splits on spaces and colons. If the AppDir path contains a
  space, colon, tab or newline, every redirect is refused and the WebKit
  helpers do not start. The runtime mounts the image at
  `$TMPDIR/.mount_` followed by the start of the AppImage file name, and
  `APPIMAGE_EXTRACT_AND_RUN` extracts under `$TMPDIR/appimage_extracted_…`.
  So `TMPDIR`, the start of the file name and any extraction directory must
  not contain those characters. This is a limitation, not a fallback.
- The real functions are looked up once with `dlsym(RTLD_NEXT, …)` under
  `pthread_once`, from the constructor or from whichever interposed call runs
  first, so concurrent first calls cannot race.
- `dlopen` calls the next definition from inside the library. A relative name
  therefore no longer sees its real caller's RUNPATH. After restoration the
  only RUNPATH left is the application's own `$ORIGIN/../lib`, which equals an
  `LD_LIBRARY_PATH` entry.

The tests compile it with the C fixtures in
[`redirect-fixtures/`](redirect-fixtures). A parent has the redirect as its
first `DT_NEEDED` entry and runs with no `LD_PRELOAD` or `LD_LIBRARY_PATH`. It
starts a helper with an empty environment through each interposed call and
from eight threads. Host and AppDir copies of the helper and module report
which one ran.

Moving this into the application binary would need Rust changes, which are
for the parent change to decide.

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
2.1-3.1ubuntu0.22.04.1. It built `0977eab` with `pnpm desktop:build`. The
bundler's image was `870dd2c9…`.

**With the committed manifest the step fails, as it should.** The
reconciliation reports one disagreement: `manifest gcc-12 does not list binary
package gcc-12-base`. On Ubuntu `/usr/share/doc/libatomic1` is a link to
`gcc-12-base`, so the AppDir's `usr/share/doc/libatomic1/copyright` belongs
to `gcc-12-base`. `appimage-review.json` lists only `libatomic1` for that
source. The record is not changed here (see [Integration](#integration)).

**With that one entry corrected in a scratch copy** (`"gcc-12-base"` added to
the `gcc-12` packages, in both the repository copy and the AppDir's
`SOURCES.json`), the step passed. The three `InRelease` files had a good
signature from the 2018 archive key. They were dated 21 April 2022 for
`jammy` and 17 December 2026 for `jammy-updates` and `jammy-security`. The
image held 345 package files from 126 `.deb` files, each bound to a signed
`Packages` entry, and from 94 source packages, each bound to its signed `.dsc`
and to the manifest. There were 168 restored and 177 unchanged files, 4
generated caches, 12 own files and 32 links. Eight entries were removed: the
loader, its link, libtiff, libjbig, libdeflate and their three copyright files.
The output was `7a4d54a6…`, digest `b1f2e203…`, on the pinned 944632-byte
runtime (`617aa773…`). The redirect was `ae576b3d…`.

| Run | Host | Result |
| --- | --- | --- |
| AppImage, `APPIMAGE_EXTRACT_AND_RUN=1` | `ubuntu:22.04` without any WebKitGTK, JavaScriptCore or GTK package or file | Up after 15 s with the release screen (heading, load error and the empty-catalogue detail). Main process, both helpers and the injected bundle all come from the AppDir. The helpers' `LD_PRELOAD` is the AppDir library's absolute path; the main process has none |
| Same | `debian:bookworm-slim`, same exclusions | Same, and the screen is pixel-identical to Jammy (ImageMagick AE 0) |
| `--appimage-extract`, run AppRun | Jammy **with** host WebKitGTK 2.50.4 | Same as bare Jammy. No process maps a host WebKit file |
| Control: AppDir `WebKitNetworkProcess` deleted | Jammy with host WebKitGTK | Refused on stderr, then `Unable to spawn … WebKitNetworkProcess (No such file or directory)`. The host helper never runs |
| Control: AppDir injected bundle deleted | Jammy with host WebKitGTK | The WebProcess logs `Error loading the injected bundle …: <AppDir>/…/libwebkit2gtkinjectedbundle.so: cannot open shared object file: No such file or directory` and maps no bundle. WebKit continues without one; the host bundle is never opened |
| Control: extracted into `/tmp/dir with space` | Bare Jammy | Refused: the path `contains a space, colon, tab or newline, which LD_PRELOAD cannot carry`. The application aborts as above |
| Step input: cached `libxau6` `.deb` with one byte appended | Jammy | `SHA-256 … is not in a signed Ubuntu index`, no output |
| Step input: an ELF copied to `usr/lib/Practice Exam/extra.so` | Jammy | `is an ELF among the application files and has no review`, no output |
| Step input: `loaders.cache` replaced by a link to a file outside | Jammy | `absolute link …` and `… must be a regular file`, no output. The outside file is unchanged |

The bare test hosts needed only ordinary host libraries that linuxdeploy
excludes (glibc, `libstdc++`, X11/xcb, GL/EGL/GLES via libglvnd and Mesa,
fontconfig, freetype, harfbuzz, fribidi, expat, gmp, gpg-error, com_err,
zlib and Wayland client). FUSE is not available in the containers, so the
image was run with `APPIMAGE_EXTRACT_AND_RUN=1` or after `--appimage-extract`,
never mounted. The inventory and no-Python scanner were not rerun on this
image. Earlier, on an image from the same inputs, the inventory failed as
expected on the changed pins and the unreviewed restored libraries and
redirect.

Unit tests (`node --test scripts/desktop-ci/*.test.mjs`) use synthetic ELF
files, a package database in memory and a throwaway GPG key. They cover
these cases:

- the restore path and every fail-closed case above
- links checked before anything is read or written, including a
  `loaders.cache` link that points outside or stays inside
- unreviewed ELF files among the application files and caches
- package bytes whose `DT_NEEDED` adds or drops a TIFF-stack dependency
- the audit of the finished tree, and outputs published without replacing a file
- signed indexes: unsigned or edited `InRelease`, another key, text outside
  the signature, non-Ubuntu fields, index files and caches that differ from
  their signed hashes, and `.deb` files and sources that are missing,
  different or ambiguous
- every manifest disagreement
- the redirect with the C fixtures

Each of these mutations of the redirect fails at least one test: host
fallback, preload by name, a `NULL` `dlopen` without `dlerror`, no separator
check, no preload on spawn, no canonical-path check and no trailing slash.
The `pthread_once` initialisation is not race-tested. With it removed, every
test still passes because the constructor runs before any thread. POSIX-only
tests skip on Windows. The redirect and GPG tests skip without a C compiler
on Linux or without `gpg` and `gpgv`.

## Integration

These belong to the parent change.

- **Workflow.** The step runs after `pnpm desktop:build` on ubuntu-22.04,
  replaces the bundled AppImage before `bundles.mjs verify` and uploads the
  report with the evidence. It needs network access to `archive.ubuntu.com`
  for the signed indexes (about 75 MB; cache them with `--indexes`) and for
  126 packages through `apt-get download` after `apt-get update` (about
  69 MB; cache them with `--debs`). It also needs `gpgv` and the Ubuntu
  keyring, `cc`, `patchelf` and `squashfs-tools`, all already on the runner.
  Cached files are always checked again.
- **Review record and policy.** `appimage-review.json` must list
  `gcc-12-base` under `gcc-12`, or the step fails. Its Ubuntu file pins are the
  bundler's bytes; the report gives the `.deb` member hashes that ship. The
  record drops `libtiff5`, `libjbig0` and `libdeflate0`, takes the new
  `loaders.cache` hash, adds the redirect as an MIT project component and
  notes the binary's new `DT_NEEDED`. Changing the file pins means changing
  the reconciliation to compare `sha256` instead of `bundled`. The README rows
  for "Ubuntu packages" and "jbigkit" change accordingly. Licence, source and
  approval decisions remain open, and the AppImage stays blocked.
- **Updates.** A new WebKitGTK must still name the same directory, or the step
  fails. A new TIFF dependency outside the reviewed stack also fails the step.
  A new Ubuntu archive key means a new pin in `ubuntu-index.mjs`.
