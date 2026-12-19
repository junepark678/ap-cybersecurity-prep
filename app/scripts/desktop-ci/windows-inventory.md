# Windows installer component review for #132

**Distribution remains blocked.** `bundles.mjs verify` writes
`$RUNNER_TEMP/nsis-components-unverified.json` after the silent install, before
checking the installed notices and launching the app. This file is for the
Windows failure diagnostics upload only. It stays outside the verified
package directory and its checksums. It contains hashes and review questions.
No binary, licence text or acceptance of terms is included. The ordinary
Cargo inventory, installed-tree comparison and independent scanner still
have to pass.

The fingerprints in [windows-inputs.mjs](windows-inputs.mjs) were checked
on 2026-12-17. A match identifies observed bytes. Each component still needs
a recorded decision under ADR 0002 §8, including the applicable notices and
source provision. The notice checks look for the complete upstream files
as candidate evidence. A reviewer should decide which texts to include
before changing the notice generator or the reviewed policy.

## Retrieving the five notice candidates for independent review

From `app/`, use the project's Node version and libarchive's `bsdtar`
on Linux (`%SystemRoot%\System32\tar.exe` on Windows and `tar` on macOS).
The first command prints only JSON
metadata. The second also saves the five separate files and the same
`provenance.json` in a fresh system temporary directory outside the checkout.
It prints the directory path to stderr. Keep that directory private and
remove it after review.

```sh
node scripts/desktop-ci/windows-notice-inputs.mjs
node scripts/desktop-ci/windows-notice-inputs.mjs --extract
```

The [helper](windows-notice-inputs.mjs) uses the exact archive URLs and
SHA-256 pins from [windows-inputs.mjs](windows-inputs.mjs). It checks the
download before staging it in a private temporary directory. Windows tar
needs a seekable archive for reliable ZIP listing. The helper requires each
path exactly once in `bsdtar -tf package`, reads it with
`bsdtar -xOf package MEMBER` and removes the archive even on failure.
It checks the candidate's prefix, byte count and full SHA-256 before
writing review files. The report records upstream sources, download URLs,
archive hashes, member paths and candidate sizes and hashes. It contains
no notice text. Missing or changed inputs fail the entire run.

| Package | Exact member | Candidate bytes |
| --- | --- | ---: |
| Tauri's NSIS 3.13 ZIP | `nsis-3.13/COPYING` | 15,632 |
| nsis-tauri-utils 0.6.1 release ZIP | `LICENSE_MIT` (source copy below) | 1,110 |
| tauri-bundler 2.11.1 crate | `tauri-bundler-2.11.1/LICENSE-MIT` | 2,159 |
| Microsoft.Web.WebView2 1.0.3800.47 NuGet package | `LICENSE.txt` | 1,487 |
| Same NuGet package | `NOTICE.txt` | 3,894 |

The plugin's [source file at the pinned commit](https://raw.githubusercontent.com/tauri-apps/nsis-tauri-utils/0e7fc3e4bb8abef88a58c2f8a0644c75bf4334ab/LICENSE_MIT)
is the inventory candidate. The ZIP member is 1,131 bytes with SHA-256
`29ac80422dbee6104256b5ce1d45950511fc2a17536f230936daf4c6ac05be39`.
The helper checks both raw hashes, then confirms that expanding the source
file's 21 LF endings to CRLF reproduces the ZIP member exactly. It keeps
the original source bytes. The other four candidates are unchanged archive
members, including the CRLF in NSIS `COPYING`.

On 2026-12-17 the five files totalled 24,282 bytes. Two independent
downloads produced identical JSON (SHA-256
`0c5fb68f4a35219dcaa8c55337e671f1211f71fe38ed9c028806ca512439cb5f`).
The SDK files concern the static loader. The helper never requests the
Evergreen bootstrapper or its terms. It does not accept terms, change the
shipped notices, supply an inventory approval or settle the decisions below.

## Reproducing the observations

- [Tauri CLI 2.13.1](https://static.crates.io/crates/tauri-cli/tauri-cli-2.13.1.crate)
  contains a Cargo.lock pin for tauri-bundler 2.11.1. Its checksum matches
  the crate archive in the input table. Both crates record commit
  `e8a798648533627cda58889c09ec970a47e56dc8`.
  [The bundler](https://github.com/tauri-apps/tauri/blob/e8a798648533627cda58889c09ec970a47e56dc8/crates/tauri-bundler/src/bundle/windows/nsis/mod.rs)
  tries `NSIS_PATH` or PATH before its Windows fallback. The compiler is
  build-only. A cached or system toolchain must still produce matching
  installer components. Inspect the generated `release/nsis/x64/installer.nsi`
  and its includes. The script fingerprint normalizes line endings, six
  build path prefixes and the numeric size. The include fingerprint hashes
  the sorted JSON array of relative paths and raw SHA-256 pairs, including
  Tauri's added UTF-8 BOM. Reproduce both pins from the SHA-256-verified
  tauri-bundler 2.11.1 crate in the input table. Take all 11 files below
  `src/bundle/windows/nsis/includes/` with their relative paths and add
  `languages/English.nsh` as `English.nsh`. Use LF throughout for one set
  and CRLF throughout for the other, then prefix each file with the BOM.
  [Windows job 154089779480](https://github.com/junepark678/ap-cybersecurity-prep/actions/runs/49989584311/job/154089779480)
  matched all 12 CRLF hashes. The scanner hashes raw files and rejects
  mixed sets. This identifies inputs only and leaves notice review open.
  Changes to the template or app version require
  rechecking this evidence.
- Compare the NSIS ZIP against both the bundler's SHA-1
  `db14f8af2ea346b786c6ae19343f61aaf5e09b8e` and the recorded SHA-256.
  Run `7z x` separately on the installer and extracted `uninstall.exe`.
  Match DLLs to `Plugins/x86-unicode` in the two ZIPs. The wizard image
  comes from `Contrib/Graphics/Wizard/win.bmp`. Compare bytes
  `[0x400, 0x8600)` in each launcher with the corresponding range in
  `Stubs/lzma_solid-x86-unicode` (full stub SHA-256
  `8c9b997c456a4e0fef32baf78bb3557e48403efec129d56a311b079a081bc699`).
  This fingerprints the code and data sections. Headers, resources and
  compiled NSIS actions cannot be authenticated from that range alone.
- The [locked binding](https://github.com/wravery/webview2-rs/blob/edc2caf886175ccaebe86078c9cfe1ae2a187328/crates/bindings/src/lib.rs)
  links `WebView2LoaderStatic` on MSVC. Compare the runtime crate's
  `x64/WebView2LoaderStatic.lib` with `build/native/x64/WebView2LoaderStatic.lib`
  in the [Microsoft SDK](https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.3800.47).
  The identical hash ties the build input to that SDK. Review its BSD
  licence and NOTICE separately from the Rust binding's MIT text.
- [Tauri's WebView2 section](https://github.com/tauri-apps/tauri/blob/e8a798648533627cda58889c09ec970a47e56dc8/crates/tauri-bundler/src/bundle/windows/nsis/includes/webview2.nsh)
  embeds the bootstrapper under `$TEMP`. The
  [Evergreen runtime](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution)
  is shared separately. Compare the extracted EXE against the direct
  Microsoft download in the input table. The redirect can change and
  Tauri can reuse a cached file. Inspect each new digest and signer
  before updating the pin. The observed EXE's primary Microsoft Corporation
  signature and timestamp passed `osslsigncode verify -index 0` with
  [Microsoft's 2011 and 2010 roots](https://www.microsoft.com/pkiops/docs/repository.htm)
  and the Code Signing PCA 2024 and Time-Stamp PCA 2010 CRLs. CI checks
  the exact file hash. It does not perform a live revocation check.

## Decisions and remaining evidence

1. [NSIS COPYING](https://nsis.sourceforge.io/License) covers the stub,
   built-in plugins and graphics under Zlib with separate compression
   terms. ADR 0002's Zlib extension covers Rust crates. Decide whether
   to extend it to these NSIS components. Either review the default LZMA
   module under CPL-1.0, its linking exception and source obligations, or
   explicitly select Zlib compression and regenerate the stub evidence.
2. Review the [Tauri plugin source](https://github.com/tauri-apps/nsis-tauri-utils/tree/0e7fc3e4bb8abef88a58c2f8a0644c75bf4334ab)
   and the installer template. Both offer MIT terms. The plugin tag has
   no Cargo.lock, so the prebuilt DLL's linked dependency versions
   still need evidence from its producer or a reviewed locked rebuild.
3. Review Microsoft's [Evergreen terms](https://developer.microsoft.com/microsoft-edge/api/eula/webview2?locale=en-us)
   from the [bootstrapper download](https://developer.microsoft.com/en-us/microsoft-edge/webview2/).
   Hash the UTF-8 `evergreenHtml` field. Sections 2, 3 and 9 raise
   acquisition, distribution, indemnity, agreement and end-user disclosure
   questions, including SmartScreen and applicable update notices. Decide
   whether to accept and implement those requirements or amend ADR 0002
   to require an already installed runtime. Neither option is assumed.
4. The Linux reproduction used the pinned CLI with the repository config,
   a stand-in PE, Debian makensis 3.13, Tauri's Windows NSIS resources
   and 7-Zip 26.06. It established the two archive layouts.
5. The hosted Windows job linked above installed and launched
   `practice-exam.exe` from PR head `fdb4270`. The session report recorded
   WebView2 158.0.4370.61, verified process ownership and completed in
   10,098 ms with no session errors. The page reported the expected
   `https://tauri.localhost` origin and `Practice Exam` title. The empty
   release catalogue displayed an error, so this run gives no evidence
   of opening a production exam. The scanner recognized the pinned wizard
   image and the inventory enumerated the nested uninstaller DLLs.
   The inventory still rejected unreviewed binaries, installer-only
   files and missing notices. No distribution approval follows from launch.
