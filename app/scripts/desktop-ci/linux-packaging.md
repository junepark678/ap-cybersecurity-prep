# Unmodified Ubuntu library bytes in the AppImage (#132)

[ADR 0002 section 8](../../../docs/decisions/0002-tauri-desktop-shell.md#8-build-and-ci)
permits *unmodified* LGPL system libraries in the AppImage. The
[Linux package review](../native-inventory-linux/README.md) found that all
172 Ubuntu ELF files in the Tauri AppImage differ from the installed bytes.
[linux-library-bytes.mjs](linux-library-bytes.mjs) is a tested post-bundle
step that ships every Ubuntu file with the exact bytes of its archive package
and still runs on a host without WebKitGTK. The Linux bundle job calls it
from `bundles.mjs verify` before inspecting or launching the AppImage.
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
   `617aa773…`). Its signature sections must be empty. In
   `usr/share/doc/practice-exam/`, both `SOURCES.json` and
   `COMMON-LICENSES.txt` must be regular files matching the checked-in
   `appimage-review.json` and `appimage-common-licenses.txt` respectively.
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
   are checked the same way and fetched again on any mismatch. The cache is
   untrusted: it must be a real directory, and each entry is opened with
   `O_NOFOLLOW` and must be a regular file, so a link or special file there
   fails the run. A new entry is written to a temporary file with a random
   name, created exclusively (`O_EXCL`), and renamed over the entry. gpgv
   reads a private copy of each `InRelease` in a new directory.
5. **Plans the TIFF omission** unless `--keep-tiff` is passed (see
   [jbigkit](#jbigkit)). From the bundler's bytes it takes the loader, its
   `usr/lib` link and the libraries only it needs (`DT_NEEDED` closure), and
   their copyright files when the package has nothing else in the tree. The
   closure follows `usr/lib` links to their files, so a library still needed
   by a link name stays. Every link to a removed file goes with it. The plan
   fails if it would remove a package other than `libtiff5`, `libjbig0` or
   `libdeflate0`, if any remaining ELF needs a removed file name, soname or
   link name, or if any `libjbig0` file remains. Those packages are never
   fetched.
6. **Proves the bytes against the archive.** Each remaining owning package is
   fetched at its installed version with `apt-get download`, or taken from
   `--debs`. Whatever fetched it, the `.deb` SHA-256 and size must appear in a
   signed `Packages` index for that exact name, version and architecture. Its
   source package and version from that entry must have exactly one `.dsc` in
   the signed `Sources` indexes. Its control fields must match. Each member is
   read from a `dpkg-deb -x` extraction and must be a regular file that stays
   inside it. The installed copy must equal the member. The AppDir copy must
   either equal it or be an ELF with the same GNU build ID. Each omitted
   package file is bound to its actual owning package without a download:
   that package's installed name, version and architecture must be in a
   signed `Packages` index, every entry for it must name the same source,
   and that source must have one signed `.dsc`.
7. **Rechecks the omission on the shipped bytes.** A restored library can
   have different `DT_NEEDED` entries from linuxdeploy's copy with the same
   build ID. The plan is recomputed on the package bytes and must remove
   exactly the same files, and no kept ELF may need any name of a removed
   library, link names included. Only
   then does anything change: the member bytes and mode replace each rewritten
   file by rename, the omitted files and links go and the one `loaders.cache`
   block is dropped. The changed tree is then audited against the report.
   Every entry must be accounted for exactly once, links must match, package
   files must have their proved bytes, nothing removed may remain and no ELF
   may be unreviewed.
8. **Reconciles the report with the source manifest.** Ownership must be
   exact both ways. Every shipped package file must be listed in
   `SOURCES.json` under the source package and version from the signed index,
   and its actual owning binary package must be listed there. The manifest's
   `.dsc` URL and SHA-256 must be the signed ones, and its file pins must equal
   the shipped archive member bytes. Every listed binary package must own
   at least one shipped file under that source. The separate build record
   `appimage-omitted.json` identifies removed files by their bundled hashes,
   package owners, archive paths and signed source descriptors.
   The 13 common licence texts must match both their separate pins and
   the `base-files` source row, including its owner and descriptor. On any
   disagreement the step writes `manifest-corrections.json` in `--work` and
   fails: the problems, and per source what the record would list if it
   followed the provenance found (packages to add or remove, each package's
   shipped and omitted files, files, pins and descriptor changes), with the
   full file and omission records. It never changes the record.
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
   removed, own, generated and link entries, each omitted package file with
   its owner, version, member path, bundler SHA-256 and signed source, the
   names the omission made unavailable, the signed index dates, the redirect
   and the image hashes.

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
  copy without any library search path, even from an empty environment. It
  also gets `LD_LIBRARY_PATH` starting with the AppDir's `usr/lib`, followed
  by the inherited value if there is one. The Ubuntu helper binaries have no
  RUNPATH, so without this a helper started with no inherited
  `LD_LIBRARY_PATH` would take `libwebkit2gtk-4.1.so.0` and the rest from
  the host, or fail on a host without them. The main process loads the
  redirect by `DT_NEEDED` and has no `LD_PRELOAD`. Anything else it spawns
  gets its environment unchanged.
- `execvpe`, `execvp` and `posix_spawnp` end in libc's own functions for
  every path, redirected or not. libc's behaviour outside the WebKit
  directory is therefore unchanged, including `execvpe` and `execvp`
  running a file without a `#!` line through `/bin/sh` after `ENOEXEC`.
  `execve` and `execv` never did that.
- `LD_PRELOAD` splits on spaces and colons and `LD_LIBRARY_PATH` on colons
  and semicolons. Both expand `$ORIGIN`, `$LIB` and `$PLATFORM` (also in
  braces), which could name some other directory, including a host one, so
  the helper would run without this copy and load host modules. If the
  AppDir path contains a space, colon, semicolon, tab, newline or `$`, every
  redirect is refused and the WebKit helpers do not start. The runtime mounts
  the image at `$TMPDIR/.mount_` followed by the start of the AppImage file
  name, and `APPIMAGE_EXTRACT_AND_RUN` extracts under
  `$TMPDIR/appimage_extracted_…`. So `TMPDIR`, the start of the file name and
  any extraction directory must not contain those characters. This is a
  limitation, not a fallback.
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
which one ran. The AppDir helper needs a library that only the AppDir's
`usr/lib` has and has no RUNPATH, so it starts only with the
`LD_LIBRARY_PATH` the redirect gives it. Other tests cover an inherited
`LD_LIBRARY_PATH`, paths outside the WebKit directory through every call
with the environment unchanged, a script without `#!` through `execvpe` and
`execvp`, and AppDir paths with a space, colon, semicolon, tab, `$ORIGIN`,
`${ORIGIN}`, `$LIB`, `$PLATFORM` or a bare `$`.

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
2.1-3.1ubuntu0.22.04.1. It built `0ed2a0f` with `pnpm desktop:build`; this
change touches only the post-bundle step, so the bundler's output is the
same input. The bundler's image was `86f7c9f0…`. The step ran from this
change with empty `.deb` and index caches.

**With the committed manifest the step fails, as it should.** The
reconciliation reports one disagreement: `manifest gcc-12 does not list
binary package gcc-12-base, which owns shipped
usr/share/doc/libatomic1/copyright`. On the build host
`/usr/share/doc/libatomic1` is a link to `gcc-12-base`. `dpkg -S` and the
two `.deb` files agree: `libatomic1` ships only that link, and
`usr/share/doc/gcc-12-base/copyright` is a member of
`gcc-12-base_12.3.0-1ubuntu1~22.04.5_amd64.deb` (`9635868a…`, signed
`jammy-security` entry, source `gcc-12` with the record's `.dsc`
`b8bc4f46…`). `manifest-corrections.json` names exactly one change: add
`gcc-12-base` to the `gcc-12` packages. No file, pin or descriptor changes.
The record is not changed here (see [Integration](#integration)).

**With that one entry added in a scratch copy** (in both the step's copy of
`appimage-review.json` and the AppDir's `SOURCES.json`), the step passed.
The three `InRelease` files had a good signature from the 2018 archive key.
They were dated 21 April 2022 for `jammy` and 17 December 2026 for
`jammy-updates` and `jammy-security`. The image held 345 package files from
126 `.deb` files, each bound to a signed `Packages` entry, and from 94 source
packages bound to signed `.dsc` entries. That manifest listed 93 sources
and pinned the six common texts separately. The corrected manifest also
records their source, `base-files` 12ubuntu4.7. There were 168
restored and 177 unchanged files, 4 generated caches, 12 own files and 32
links. Eight entries were removed: the loader, its link, libtiff, libjbig,
libdeflate and their three copyright files. Each of the seven removed
package files was bound to its actual owner (`libgdk-pixbuf-2.0-0`,
`libtiff5`, `libjbig0`, `libdeflate0`) and that owner's signed source. The
output was `7b82dac8…`, digest `aaea8a43…`, on the pinned 944632-byte
runtime (`617aa773…`). The redirect was `218c8745…`.

| Run | Host | Result |
| --- | --- | --- |
| AppImage, `APPIMAGE_EXTRACT_AND_RUN=1` | `ubuntu:22.04` without any WebKitGTK, JavaScriptCore, GTK, GdkPixbuf or libsoup package or file | Up after 20 s with the release screen (heading, load error and the empty-catalogue detail). Main process, both helpers and the injected bundle all come from the AppDir. The helpers' `LD_PRELOAD` is the AppDir library's absolute path and their `LD_LIBRARY_PATH` starts with the AppDir's `usr/lib`; the main process has no `LD_PRELOAD` |
| `--appimage-extract`, run AppRun | Jammy **with** host WebKitGTK 2.50.4 | Same. No process maps a host WebKit, JavaScriptCore, GTK or GDK file |
| Control: extracted into `/tmp/app$ORIGIN` | Jammy with host WebKitGTK | Refused: the path `contains a space, colon, semicolon, tab, newline or '$'`. The application aborts with `Unable to spawn … WebKitNetworkProcess (No such file or directory)`. The host helper never runs |
| Step input: committed record with `bogus-package` added under `gdk-pixbuf`, or `bogus-tiff` under `tiff` | Jammy | `manifest package … owns no file shipped or omitted under …`, no output |
| Step input: a cached `InRelease` replaced by a link to a copy outside the cache | Jammy | `cache entry … is a link`, no output |
| Step input: links planted at the old fixed `.part` names, pointing outside the cache, with one index entry missing | Jammy | Passes. The missing entry is fetched into a new regular file; the link target is unchanged |

The bare test host needed only ordinary host libraries that linuxdeploy
excludes (glibc, `libstdc++`, X11/xcb, GL/EGL/GLES via libglvnd and Mesa,
fontconfig, freetype, harfbuzz, fribidi, expat, gmp, gpg-error, com_err,
zlib and Wayland client). FUSE is not available in the containers, so the
image was run with `APPIMAGE_EXTRACT_AND_RUN=1` or after `--appimage-extract`,
never mounted. Starting `usr/bin/practice-exam` without AppRun fails on its
own transitive libraries (RUNPATH is not inherited), so AppRun stays the
only launcher. The inventory and no-Python scanner were not rerun on this
image.

Unit tests (`node --test scripts/desktop-ci/*.test.mjs`) use synthetic ELF
files, a package database in memory and a throwaway GPG key. They cover
these cases:

- the restore path and every fail-closed case above
- links checked before anything is read or written, including a
  `loaders.cache` link that points outside or stays inside
- unreviewed ELF files among the application files and caches
- package bytes whose `DT_NEEDED` adds or drops a TIFF-stack dependency
- a kept library that needs a removed link name, on the bundler bytes and on
  the package bytes, and a library kept because a `usr/lib` link name needs it
- omitted files bound to their owner, and an omitted package missing from
  the signed index
- the audit of the finished tree, and outputs published without replacing a file
- signed indexes: unsigned or edited `InRelease`, another key, text outside
  the signature, non-Ubuntu fields, index files and caches that differ from
  their signed hashes, and `.deb` files and sources that are missing,
  different or ambiguous
- a cache that is a link or holds links, directories or named pipes, and
  links at the old fixed temporary names
- every manifest disagreement, including a bogus or absent package in a
  source the omission touched and an omitted file under the wrong source or
  owner, and the provenance corrections
- the redirect with the C fixtures

Each of these mutations fails at least one test: no `$` and `;` check, no
`$` check alone, no `LD_LIBRARY_PATH` for helpers, `execvpe` through
`execve`, no link names in the removed names, a closure that ignores links,
a cache read that follows links, a fixed `.part` name, and excusing absent
packages in a source with an omission. Earlier mutations still fail too:
host fallback, preload by name, a `NULL` `dlopen` without `dlerror`, no
preload on spawn, no canonical-path check and no trailing slash. The
`pthread_once` initialisation is not race-tested. With it removed, every
test still passes because the constructor runs before any thread.
POSIX-only tests skip on Windows. The redirect and GPG tests skip without a
C compiler on Linux or without `gpg` and `gpgv`.

## Integration

- **Workflow.** The step runs after `pnpm desktop:build` on ubuntu-22.04.
  It leaves the bundler output untouched and writes a new image directly
  into the verification directory. The job includes `appimage-provenance.json`
  in its evidence on success and preserves `manifest-corrections.json` on a
  record mismatch. It needs network access to `archive.ubuntu.com`
  for the signed indexes (about 75 MB; cache them with `--indexes`) and for
  126 packages through `apt-get download` after `apt-get update` (about
  69 MB; cache them with `--debs`). It also needs `gpgv` and the Ubuntu
  keyring, `cc`, `patchelf` and `squashfs-tools`, all already on the runner.
  Cached files are always checked again. Before building, the Jammy bundle
  job explicitly installs the reviewed versions of `libatomic1` and
  `gcc-12-base`. A runner can retain an older version after its archive
  leaves the signed indexes. Update both workflow pins together with the
  GCC review record. The workflow test checks that they agree.
- **Review record and policy.** The shipped record lists `gcc-12-base` under
  `gcc-12` and pins the revised loader cache. The Linux inventory checks
  the project redirect and its notice separately. The launcher and system
  component reviews remain open and distribution stays blocked.
- **Updates.** A new WebKitGTK must still name the same directory, or the step
  fails. A new TIFF dependency outside the reviewed stack also fails the step.
  A new Ubuntu archive key means a new pin in `ubuntu-index.mjs`.
