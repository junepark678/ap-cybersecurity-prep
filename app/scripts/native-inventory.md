# Native dependency and licence inventory

`native-inventory.mjs` implements the native licence inventory of ADR 0002 sections 8 and 13 (issue #132). It is a Node script with no dependencies. It is generated independently of the no-Python scanner (`native-scan.mjs`, `check-no-python.mjs`) and of licence approval in the web build: it reads locked Cargo metadata and the extracted bundle itself, and it fails closed.

It produces two files:

1. an inventory JSON that the scanner consumes (`--inventory`), and
2. the Rust notices to append to `THIRD-PARTY-LICENSES.txt` so they travel in every installer.

## Commands

### Before bundling: the Rust notices

`THIRD-PARTY-LICENSES.txt` has to hold the Rust notices before `tauri build` packs it, but the full inventory below needs the compiled binary and the extracted bundle. `native-inventory-rust-notices.mjs` does the crate half alone, from the same locked Cargo metadata and the same policy:

```sh
node scripts/native-inventory-rust-notices.mjs \
  --manifest src-tauri/Cargo.toml \
  --target x86_64-unknown-linux-gnu \
  --output rust-notices.txt --crates rust-crates.json --verify-upstream
cat rust-notices.txt >> THIRD-PARTY-LICENSES.txt     # then bundle
```

- `--target` is required and repeats, as below. Pass every target the bundles build; a crate linked on any of them is included, so the file is the same for every installer of one run.
- `--output` and `--crates` are created with exclusive write. Without `--output` the notices go to standard output. `--crates` writes the crate inventory (runtime, build-only and first-party crates, per-target counts, and the SHA-256 of `Cargo.lock`, the policy and the notices).
- `--check FILE` compares a notices file already made (or already packed) with what the locked graph derives now and exits 1 on any difference. It writes nothing.
- `--verify-upstream` re-reads every reviewed notice used by this graph from its upstream repository at the pinned commit (network, public files only) and fails on any difference.
- It fails closed exactly as the inventory does, and nothing is written when it fails. A failure ends with the targets it blocks, for example `blocked targets: aarch64-apple-darwin (12 crates)`.

After bundling, give the same file to the inventory with `--expect-notices` (below). The inventory then fails if the notices that were packed are not the ones derived from the bundled build's graph, and records their SHA-256 as `inputs.notices`.

### After bundling: the inventory

```sh
node scripts/native-inventory.mjs \
  --manifest src-tauri/Cargo.toml \
  --target x86_64-unknown-linux-gnu \
  --native src-tauri/target/x86_64-unknown-linux-gnu/release/<binary> \
  --format appimage --bundle <the .AppImage> \
  --payload <extracted AppImage root> --installed <clean installed tree> \
  --output native-inventory.json --notices rust-notices.txt --expect-notices rust-notices-packed.txt
```

- `--target` is required and repeats (a universal macOS build passes `aarch64-apple-darwin` and `x86_64-apple-darwin`). A crate that is linked on any target is runtime.
- `--format` is `deb`, `appimage`, `nsis`, `dmg` or `zip`. Without it only the crates and the native binary are inventoried.
- `--payload` and `--installed` are the same extracted trees the scanner sees: `dpkg-deb -x`, `unsquashfs`, `7z x`, the mounted DMG, and the clean installed tree. A `deb` also needs `--control` (`dpkg-deb -e`).
- `--package NAME` picks the shipped binary when a workspace has more than one; `--feature` and `--no-default-features` are forwarded to `cargo metadata`; `--policy FILE` replaces `native-inventory.policy.json`.
- `--output` and `--notices` are created with exclusive write, so an inventory left from another build can never be mistaken for this one. `--expect-notices FILE` is the notices packed before bundling (see above); the run fails if they differ from the ones derived now.

Then the scanner runs with that inventory:

```sh
node scripts/check-no-python.mjs --native <binary> --bundle <bundle> --installed <tree> \
  --inventory native-inventory.json --report scan.json
```

Cargo is run as `cargo metadata --locked --format-version 1 --filter-platform <target>` from the manifest's folder, so it reads the same `rust-toolchain.toml` and `.cargo/config.toml` as the build and a drifted `Cargo.lock` fails. `Cargo.lock` is then read again: every runtime crate must be present with a checksum and a registry the policy lists.

## What the inventory says

| Key | Meaning |
|---|---|
| `runtime` | Names the scanner's `reconcile()` checks: `cargo:<crate>@<version>` for the shell and each runtime crate, plus `<kind>:<name>[@version]` for each matched bundle component. Build-only crates and OS-provided components are never here. |
| `binaries` | SHA-256 → component name for the native binary, the bundle itself when it is a native executable (AppImage, NSIS), and every ELF, Mach-O or PE file in the trees. |
| `differences` | Installed tree differences with exact hashes and a reviewed reason (`{ path, extracted, installed, reason }`). Empty when the trees match. |
| `crates.runtime` | Per crate: licence expression, the licence applied, tier, approval, notice files (name and hash), `noticeSource` (where a reviewed notice file came from: `upstream` or `sibling`, otherwise `null`), and source provision (crates.io page, archive URL and Cargo.lock checksum). |
| `crates.buildOnly` | Build scripts, build dependencies, procedural macros and what only they reach. Listed with their licences and never approved or redistributed. Dev-dependencies are not traversed. |
| `crates.firstParty` | Workspace members linked into the shell. |
| `components` | Per redistributed non-crate component: licence, approval, source provision and pinned copyright evidence. |
| `osProvided` | Components the installer relies on but does not ship (for example WebKitGTK from a `deb` dependency, WebView2, WKWebView). |
| `inputs` | SHA-256 of `Cargo.lock`, the policy file, the Rust notices, the native binary and the bundle. |

Runtime means reachable from the shell through normal dependency edges. A procedural macro runs inside the compiler, so it and everything only it reaches is build-only. Build-script edges are build-only.

## What fails

Every problem is collected and reported together; nothing is skipped.

- A licence expression that does not parse, uses the deprecated `+` suffix, a `LicenseRef`, a `WITH` exception the policy does not tie to a licence, or names a licence outside the policy. `OR` (and the legacy `/`) may satisfy a clause with either side; `AND` needs both.
- Allowed licences are the ADR 0001 section 7 list (MIT, ISC, BSD-2-Clause, BSD-3-Clause, Apache-2.0, 0BSD) plus, for Rust crates, MPL-2.0 (unmodified), Unicode-3.0 and Zlib (ADR 0002 section 8). A crate using one of the three needs a reviewed entry; the plainest permissive option wins when a crate offers one.
- A runtime crate from a path outside the workspace, a git source, an unlisted registry, or a package missing from `Cargo.lock` or lacking its checksum.
- A runtime crate that ships no licence text and has no reviewed notice file, a reviewed notice file whose provenance does not match the crate (see Policy), and a reviewed notice kept for a crate that now ships its own text.
- A native binary in any tree, or the bundle itself, that no reviewed component claims, or that two components claim, or one hash claimed as two components.
- A component whose copyright evidence is missing or whose hash changed, a copyleft or system-library licence with no source provision, a component that matches no file, and (AppImage only) a `share/doc/*/copyright` or `share/licenses` file that no component references.
- A nested archive other than a readable gzip member, an unreadable archive, or an unsafe file name, because binaries inside could not be inventoried.
- A `deb` dependency that is neither a reviewed OS-provided package nor a reviewed component, a reviewed OS-provided package that is not in `Depends`, or any installed tree difference without a reviewed reason.

## Policy

`native-inventory.policy.json` is the reviewed record, validated strictly (unknown keys are errors).

- `permissive`, `extended`, `copyleft` and `libraries` are the licence tiers. `libraries` (unmodified LGPL system libraries) can only be used by components built for `appimage` alone.
- `crates` are reviews pinned to an exact name and version: `applied` (the licence the crate is used under), `basis`, `unmodified: true`, and either `texts` (file name → SHA-256 of the licence text read) or a `notice` file kept under `native-inventory-notices/` for a crate that ships none. The tool prints the hashes in its failure so a reviewer can read the text and then pin it. Any new version needs a new review.
- A `notice` file is never a reviewer's own text. It must say exactly one of where it came from:
  - `upstream`: `repository` (`https://github.com/OWNER/REPO`), `commit` (40 hex), optional `crateDir`, `file`, and `repositoryDeclared`. The file is byte-identical to `file` in that repository at that commit, in `crateDir` or a folder above it. Offline, the crate's own published `.cargo_vcs_info.json` must record the same commit and folder, and the repository must be the one the crate declares (`repositoryDeclared: true`) or the crate must declare none (`false`, for a repository found from the commit alone). Online (`--verify-upstream`), the file is fetched again from `raw.githubusercontent.com` at that commit and its SHA-256 compared, and `crateDir/Cargo.toml` at that commit must name the same package and version (a version inherited from the workspace is read from the root `Cargo.toml`).
  - `sibling`: byte-identical to a licence text another locked runtime crate really ships (`crate`, `version`, `file`), checked against that crate's files on every run.
  A notice taken from a later commit, a different repository, or anywhere else cannot be expressed, so it cannot pass.
- `components` are reviewed bundle components: `files` globs (relative to the extracted trees), a `licences` expression, `copyright` evidence (`path`, `sha256`, and a `root` of `payload`, `installed` or `policy`), `source` (required for MPL and LGPL), `approval`, and `unmodified: true`. A component of `kind: launcher` is the bundle file itself (AppImage runtime, NSIS stub). `optional` skips the match-a-file check.
- `osProvided` lists what the platform provides, per format; `package` ties an entry to a `deb` `Depends` name.
- `installDifferences` gives a path glob a reason, per format, for files an installer creates.

### State of the shipped policy

The 27 reviews were checked on 2026-12-17 against the actual `app/src-tauri` manifest and `Cargo.lock` of commit `ed896df` (`Cargo.lock` SHA-256 `aa4143bcf401d69a2b92003e945d50f0fdd5a556c27b288b22252f60258f7f95`, 412 locked packages), taken from the commit with `git archive`. The ADR 0002 section 8 pins are what the lock holds: `tauri` 2.13.1, `tauri-build` 2.8.1, `tauri-plugin-single-instance` 2.5.5, `wry` 0.58.2, `tao` 0.38.0, `webkit2gtk` 3.1.0. Every review is used by at least one of the graphs below, and none is stale. `cargo metadata --locked --filter-platform` was run for each target with Rust 1.98.1 (the pinned 1.100.1 was not installed; the locked graph does not depend on the compiler).

| Platform | Targets | Runtime crates | Build-only | Result |
|---|---|---|---|---|
| Linux | `x86_64-unknown-linux-gnu` | 229 | 66 | passes; notices SHA-256 `17a8c83ace59893300ac5a6629d66ca18a12821f359e87587f13a3b329b1327a` |
| Windows | `x86_64-pc-windows-msvc` | 161 | 65 | passes; notices SHA-256 `fe9cb01355baf2cd8eab8fbed393a1bf17e99ee651be021c373ee35a3d6f488e` |
| macOS | `aarch64-apple-darwin`, `x86_64-apple-darwin` | 174 | 51 | fails: 12 crates have no licence text (below) |

The ADR's counts (271, 210, 208) do not match these graphs, which count 296, 227 and 226 packages in all. The graphs above are the ones the lock resolves.

Notice files reviewed from upstream. Each file is byte-identical to the upstream file at that commit, and each crate's `.cargo_vcs_info.json` records the commit and folder (offline), and `--verify-upstream` re-read them over the network:

| Crate | Used under | Upstream file | Repository at commit | SHA-256 |
|---|---|---|---|---|
| `alloc-stdlib` 0.3.0 | BSD-3-Clause | `LICENSE` | `dropbox/rust-alloc-no-stdlib` `0a81fd69…` | `c0c56f26…18ae` |
| `dlopen2` 0.8.2 | MIT | `LICENSE` | `OpenByteDev/dlopen2` `cc80e4a0…` | `39fa2652…5dd2` |
| `libappindicator-sys` 0.10.0 | MIT (of Apache-2.0 OR MIT) | `LICENSE-MIT` | `tauri-apps/libappindicator-rs` `d9cfa26a…` | `eb227437…ff0b` |
| `webview2-com` 0.39.1 | MIT | `LICENSE` | `wravery/webview2-rs` `edc2caf8…` | `0dcf4151…ac73` |
| `webview2-com-sys` 0.39.1 | MIT | `LICENSE` | `wravery/webview2-rs` `edc2caf8…` | `0dcf4151…ac73` |

- `libappindicator-sys` declares no repository. The repository is the one in which that commit exists and in which `sys/Cargo.toml` at it names `libappindicator-sys` 0.10.0 under `Apache-2.0 OR MIT` (`repositoryDeclared: false`).
- `selectors` 0.41.0 uses a `sibling` notice: its crate and `servo/stylo` at its recorded commit (`34d25f74…`) hold no licence text, so the notice is the MPL-2.0 text `cssparser` 0.38.0 ships (identical SHA-256 `fab3dd6b…3e85`). A person should confirm that this is acceptable before distribution.

### Not resolved: the 12 macOS crates

`block2` 0.6.2, `dispatch2` 0.3.1, `objc2` 0.6.5, `objc2-app-kit`, `objc2-core-foundation`, `objc2-core-graphics`, `objc2-foundation`, `objc2-io-surface`, `objc2-quartz-core`, `objc2-web-kit` (each 0.3.2), `objc2-encode` 4.1.0 and `objc2-exception-helper` 0.1.1 ship no licence file, and `madsmtm/objc2` holds none at any of the five commits they record (`b4167b58…`, `8852b424…`, `d7d2fa23…`, `7b1abfd7…`, `8d214f54…`). Its `LICENSE.md` there only says which crates are MIT and which are Zlib, Apache-2.0 or MIT, and adds that the crates derive from Apple SDKs and that it is unclear whether distributing derived works is allowed. No newer release exists: those are the latest published versions.

The licence texts were added upstream later (commit `ee9a7ada…`, 2026-03-18, "Include license text in the repository": `LICENSE-MIT.txt` SHA-256 `f6a2e783…b070`, `LICENSE-ZLIB.txt` `fced3e7f…d80a`, `LICENSE-APACHE.txt` `0c9a5f6f…4f2a`, with `Copyright 2026 Mads Marquart`). They are not at the pinned commits, so they are not verified for these versions and are not in the policy. Using them, accepting the Apple SDK statement, or moving to a release that ships the texts is a decision for a person; until then every macOS target fails closed.

Upstream evidence, rechecked on 2026-12-17 (primary sources only; nothing changed in the policy):

- Releases. The 12 locked versions are still the newest on crates.io, and their archives match the `Cargo.lock` checksums. No published version of any of these crates has ever shipped a licence file; older releases that were checked (`objc2` 0.6.4, 0.5.2 and 0.5.3, `block2` 0.6.1 and 0.5.1, `objc2-encode` 4.0.3 and 3.0.0, `objc2-foundation` 0.3.1 and 0.2.2, `dispatch2` 0.3.0, `objc2-app-kit` 0.3.1) ship none either. `objc2` 0.6.5 (2026-10-05) came out after `ee9a7ada…` but from a branch based on the 0.6.4 commit `8852b424…`. That branch does not contain `ee9a7ada…` (GitHub compare: diverged, 2 ahead, 438 behind). Upstream `main` still has the three texts byte-identical to `ee9a7ada…`.
- What the author said. In madsmtm/objc2#826 (closed by `ee9a7ada…`), the author was asked whether the root texts cover these earlier versions. The reply was "The license of the old crate versions are as stated in the `license` field" ([comment 6103078978](https://github.com/madsmtm/objc2/issues/826#issuecomment-6103078978)). This confirms the declared SPDX expressions the policy already parses. It does not name a licence text for those versions. Asked whether the copyright notice in those files is enough, the author replied: "Dunno how copyright law works, so can't really answer that. Probably not though, there's other contributors than me" ([comment 6107377999](https://github.com/madsmtm/objc2/issues/826#issuecomment-6107377999)). madsmtm/objc2#901 asked for the MIT copyright notices of the exact versions and was closed as a duplicate of that answer. madsmtm/objc2#23 (proposed relicensing, still open) points to #826. So upstream explicitly does **not** say that the 2026 texts are a complete notice for these versions.
- An earlier text. Until commit `cfb19922…` ("Clarify the licensing", 2025-01-22), the repository root held `LICENSE.txt`: MIT, `Copyright (c) Steven Sheldon`, SHA-256 `e353f37b12aefbb9f9b29490e837cfee05d9bda70804b3562839a3285c1df1e5` at `757cd841…`. It had been added in 2016 by `9961247c…`. `cfb19922…` replaced it with `LICENSE.md`, so it is in none of the five pinned commits. It names only the author of the original `objc`/`block` code, not the later contributors.

This leaves no notice that the tool can verify, and none that upstream says is complete. A person has to choose one of the following; each needs a recorded review and, apart from (4), a change to the notice provenance rules, which allow only the pinned commit or a sibling crate:

1. Accept `ee9a7ada…`'s `LICENSE-MIT.txt` (for the four MIT-only crates) and one text of the trio (for the other eight) as notices from a *later* commit. This goes against the author's "probably not" on whether its copyright line is complete.
2. Do the same as (1), and also ship the historical `LICENSE.txt` (`e353f37b…`, from *before* the pinned commits) for `objc2`, `block2`, `objc2-encode` and `objc2-foundation`.
3. Accept the `LICENSE.md` Apple SDK statement and decide that macOS distribution may go ahead anyway, possibly with a notice written by a reviewer. The policy forbids such notices today.
4. Keep every macOS target blocked until upstream publishes releases that ship the texts. Adopting such a release changes `Cargo.lock` and needs its own review.

## Limits

- Redistributed data files without a `copyright` file cannot be tied to a component; only binaries, `share/doc/*/copyright` and `share/licenses` files are enforced. Copyright files are pinned by hash and read by a person; the tool does not parse Debian copyright licence names.
- Crate features are those of the manifest given. Metadata for a different feature set is a different inventory.
- Nothing here executes a binary, reads imports or looks for Python; the scanner does that.

## Tests

```sh
node --test scripts/native-inventory.test.mjs scripts/native-inventory-cargo.test.mjs scripts/native-inventory-notices.test.mjs
```

The first file uses synthetic metadata, synthetic crate sources and temporary bundle trees. The second runs the real `cargo metadata --locked` against an offline directory-source workspace (skipped when `cargo` is missing), including a drifted lock file and the pre-bundle notices command end to end. The third covers notice provenance, sibling notices, blocked-target reporting, the agreement of the pre- and post-bundle notices, and the upstream verifier with an injected fetch (no network).
