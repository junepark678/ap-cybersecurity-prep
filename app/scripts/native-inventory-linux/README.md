# Linux package review for #132

[ADR 0002 section 8](../../../docs/decisions/0002-tauri-desktop-shell.md#8-build-and-ci)
permits unmodified LGPL system libraries in the AppImage with their copyright
files. The deb passes the inventory described here. **The AppImage remains
blocked.** The allowlist decisions in [policy.json](policy.json) use the
project's MIT tier. No legal sign-off is recorded.

## How the checks work

The [Linux-only Tauri overlay](../../src-tauri/tauri.linux.conf.json) places the
format's notice at `usr/share/doc/practice-exam/copyright`. This is additional
to the web and Rust notices checked by desktop CI. The AppImage also gets
`SOURCES.json` and [COMMON-LICENSES.txt](appimage-common-licenses.txt) in
the same directory. Both indexes must match the checked-in bytes. The
reader index gives paths from that directory to 13 regular files in
`usr/share/common-licenses`. Hosts missing those texts cannot produce this
AppImage.

The index records Jammy's `GPL` and `LGPL` link targets separately from
the `GPL-2.0` and `GPL-3.0` spellings in Pango's copyright file. It adds
no symlinks and leaves absolute references in package notices unchanged.
The mappings locate texts without selecting a version for any component.

The [bundle inventory](../native-inventory-bundle.mjs) reads the Linux policy
alongside the default policy only for deb and AppImage. A custom policy in a
different directory supplies its own components. Each Linux component names
exact paths and SHA-256 values. Both the extraction and the clean installation
must have every matching file and the pinned notice. The main policy still
controls licence eligibility. Unknown binaries, unmatched copyright files,
unreviewed deb dependencies and unexplained tree differences remain errors.

[appimage-review.json](appimage-review.json) is the packaged source index and
pending review record. An exact match groups repeated findings under a failing
diagnostic. Pending files supply no runtime names, binary claims or approvals.
Changing the status to `approved` is invalid. The launcher also fails the
independent requirement for a reviewed installer runtime. The scanner still
opens each package separately. A failed inventory produces diagnostic evidence
only, never an uploadable installer.

## deb

The amd64 control file names `libwebkit2gtk-4.1-0` and `libgtk-3-0` in
`Depends`. They stay outside the runtime inventory. The sole extra ELF is
`usr/lib/Practice Exam/gstreamer-1.0/libgsttauriasset.so`. The CLI 2.13.1
lockfile pins [tauri-bundler 2.11.1](https://static.crates.io/crates/tauri-bundler/tauri-bundler-2.11.1.crate)
at SHA-256 `baa88c347158626827516c91a6435d02f8d0fed820c5a2d8b9020dd7ee12722d`.
Its [plugin directory](https://github.com/tauri-apps/tauri/tree/e8a798648533627cda58889c09ec970a47e56dc8/crates/tauri-bundler/src/bundle/linux/gst-plugin)
identifies the [upstream release](https://github.com/tauri-apps/tauri-gstreamer-plugin/releases/tag/gst-plugin-tauri-v0.0.2).
The x86_64 asset, embedded plugin and deb payload matched byte for byte.

The [tagged manifest](https://github.com/tauri-apps/tauri-gstreamer-plugin/blob/17eb91d8402ed0286ed0be6a086acad8e10e6c15/Cargo.toml)
offers MIT or Apache-2.0. [The packaged notice](gst-plugin-tauri.txt) includes
the MIT text, source commit and the notices and source archive checksums of
32 Linux runtime dependencies. The upstream lockfile (SHA-256
`550165167cf55d722d8aaac7aa56a9c3ea666ff987dc1f54c2b610d6801c32fe`)
still says 0.0.1 for the root package. In a disposable source copy only that
root version was aligned with the 0.0.2 manifest. Running
`cargo metadata --locked --format-version 1 --filter-platform x86_64-unknown-linux-gnu`
and the repository's `classify` and `evaluateCrate` on this graph found 32
MIT options with texts and 29 build-only dependencies. These are the tag's
dependency pins. The prebuilt release has no independent build attestation.
The application lockfile was untouched.

## AppImage decisions still needed

| Component | Observed evidence | Pending decision |
| --- | --- | --- |
| Ubuntu packages | The [packaging step](../desktop-ci/linux-packaging.md) restores 168 ELF files from authenticated archive members. The index covers 352 shipped files from 126 binary packages and 94 Ubuntu sources. | Verify the applicable terms and source delivery for each retained component. |
| Mixed licence packages | Examples include WebKitGTK, GTK, D-Bus and libatomic with the GCC Runtime Library Exception. | Identify the applicable terms for the shipped files. The summaries list candidate terms from the source packages. |
| GTK hook, caches, schemas and typelibs | The hook comes from the embedded linuxdeploy GTK plugin. Caches are generated from the build host. | Confirm hook provenance and licences for the generated data and inputs. |
| Type 2 runtime `fedfad5` | The [build script](https://github.com/AppImage/type2-runtime/blob/fedfad51acc2860b2916a1eef32ba4a500ff31ef/scripts/common/install-dependencies.sh) patches libfuse 3.15.0 and builds squashfuse 0.5.2. The runtime links statically. Both source archives matched the script's SHA-256 pins. | Review the patched LGPL-2.1 library, source delivery and relinking materials. Verify linked sources and notices for the [observed Alpine packages](#launcher-build-evidence), including omitted mimalloc. |

The two MIT installer files in the payload are separate from that runtime.
The project builds its own MIT WebKit helper redirect and adds it as the
first dependency of the application executable. Both the redirect and its
notice are pinned in the inventory. The TIFF loader and its exclusive
dependencies, including jbigkit, are removed before verification. The
[omission record](appimage-omitted.json) preserves their provenance.
`AppRun.wrapped` matched the [Tauri mirror](https://github.com/tauri-apps/binary-releases/releases/tag/apprun-old)
and the [AppImageKit asset](https://github.com/AppImage/AppImageKit/releases/tag/continuous).
`AppRun` matched the wrapper generated by linuxdeploy `07333c6`. Their source
references and file pins are in the policy. [The supplemental notice](appimage-notices.txt)
also carries the runtime, libfuse, squashfuse and bundler notices and 18
distinct Ubuntu copyright texts for 19 binary packages. The other 107
package candidates match standalone copyright files, including shared
copies. Source
descriptors and links alone do not establish complete source delivery.

### Restored Jammy snapshot

The earlier run counted 401 tree entries and 99 copyright files before
removal. Restoration removed seven package files (including three copyright
files) and the TIFF loader symlink, then added the WebKit redirect. The
restored image at `c39375d` had 394 entries (362 regular files and 32 links)
and 96 copyright files, including the application notice. Of the 345
retained package files, 168 were restored and 177 were unchanged.

That image's index listed 339 paths under 93 sources and pinned six common
texts separately. The index at `13523ad` also listed those six under
`base-files` 12ubuntu4.7 and included the package copyright in the
supplemental notice. The current index adds Artistic, CC0-1.0, GFDL-1.2,
GFDL-1.3, GPL-1, MPL-1.1 and MPL-2.0 to both sets of pins. These seven
files add 111,665 bytes before compression. Rebuild and verify both trees
before using new installer hashes.

## Reproducing the evidence

Use the [desktop CI steps](../desktop-ci/README.md) with the Ubuntu 22.04
amd64 packages and pinned toolchains. Run the tests from `app/` with
`node --test scripts/native-inventory*.test.mjs scripts/desktop-ci/*.test.mjs`.
For a fresh review, compare the runtime's extraction with an independent
`unsquashfs` extraction, and record the bundler tool hashes.

1. Compare the prefix before SquashFS with the upstream x86_64 runtime.
   On the measured build the prefix was 944632 bytes. Only the 16 bytes of
   ELF section `.digest_md5` at offset 932096 changed. The index pins the
   unbundled asset. Inspect that section with `readelf -SW` before comparing
   a new build. Always retain the full installer SHA-256 separately.
2. Resolve installed files and symlinks with `dpkg-query` and verify GNU build
   IDs with `readelf -n`. Compare SHA-256 values and inspect `readelf -d` for
   loader changes. A matching build ID alone cannot establish unchanged bytes.
3. Collect binary and source package names and versions from `dpkg-query -W`.
   With matching Jammy source indexes enabled, use `apt-cache showsrc --only-source`
   and match both source name and version. Check each downloaded `.dsc` against
   the index SHA-256. The earlier check matched 96 descriptors before removal.
   The restored report references 94 descriptors identifying the source
   tarballs and Debian changes. Preserve the needed sources before
   the archive rotates. Compare each package's copyright text with the image
   and include missing texts when refreshing the notices.
   Stage each original copyright file under its binary package name in a
   separate directory, resolving shared documentation (for example, copy
   the `gcc-12-base` text for `libatomic1`). From `app/`, run
   `node scripts/desktop-ci/ubuntu-notices.mjs "$stage" > "$candidate"`
   with a separate output file. Compare the result with the pinned notice.
   The generator preserves the prefix and groups supplemental files by
   SHA-256. Keep trailing whitespace, including that in
   `gir1.2-ayatanaappindicator3-0.1` and `libpcre3`. Review the candidate
   and notice hash changes separately. Generation grants no approval.
4. Rebuild and exercise the inventory against both trees. A new dependency,
   unexpected binary, changed library, changed notice or missing source index
   must fail, including when both trees have the same mutation.

The local rootless Ubuntu 22.04.5 run used WebKitGTK 2.50.4 and the workflow's
package list on `cf0dc54` plus this change. Both installers launched with
the empty catalogue and matching notices. The deb passed inventory, independent
scanning and report hash verification. AppImage inspection stayed unverified.
The hosted runner may have additional packages or different versions.
Reconcile all differences before extending the policy.

## Launcher build evidence

The x86_64 artifact (12218723981) from run 39320578745 identifies commit
`fedfad51acc2860b2916a1eef32ba4a500ff31ef`. The ZIP matched the recorded
artifact digest. Its runtime, debug file and detached signature matched the
archived continuous release byte for byte. The runtime alone matches the
944632-byte prefix pin before bundling. The signature verified with the key
in the ZIP. Independent trust in that key remains open.

The [source index](appimage-review.json) records the ZIP and Docker log
hashes, Alpine 3.21 image digest and full clang command logged at 20:36:15 UTC
on 2026-10-19. The job installed musl-dev 1.2.5-r11, zstd-static 1.5.6-r2,
zlib-static 1.3.2-r1 and mimalloc2-dev 2.1.7-r0. The dependency source URLs
and recipe hashes identify matching candidate recipes from the 3.21-stable
snapshot at `8f01bd5`. The build-time APK index and archives remain unverified.

The static PIE command includes `-lmimalloc`. The matched debug symbols place
`malloc` and `mi_malloc` at the same address and `mi_version` returns 217.
The runtime licence list omits mimalloc. Its archive variant and notice remain
pending. Original objects, a link map, reproduction and relinking materials
are still outstanding. This evidence grants no distribution approval.
