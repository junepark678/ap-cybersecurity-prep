# Native dependency and licence inventory

`native-inventory.mjs` implements the native licence inventory of ADR 0002 sections 8 and 13 (issue #132). It is a Node script with no dependencies. It is generated independently of the no-Python scanner (`native-scan.mjs`, `check-no-python.mjs`) and of licence approval in the web build: it reads locked Cargo metadata and the extracted bundle itself, and it fails closed.

It produces two files:

1. an inventory JSON that the scanner consumes (`--inventory`), and
2. the Rust notices to append to `THIRD-PARTY-LICENSES.txt` so they travel in every installer.

## Commands

```sh
node scripts/native-inventory.mjs \
  --manifest src-tauri/Cargo.toml \
  --target x86_64-unknown-linux-gnu \
  --native src-tauri/target/x86_64-unknown-linux-gnu/release/<binary> \
  --format appimage --bundle <the .AppImage> \
  --payload <extracted AppImage root> --installed <clean installed tree> \
  --output native-inventory.json --notices rust-notices.txt
```

- `--target` is required and repeats (a universal macOS build passes `aarch64-apple-darwin` and `x86_64-apple-darwin`). A crate that is linked on any target is runtime.
- `--format` is `deb`, `appimage`, `nsis`, `dmg` or `zip`. Without it only the crates and the native binary are inventoried.
- `--payload` and `--installed` are the same extracted trees the scanner sees: `dpkg-deb -x`, `unsquashfs`, `7z x`, the mounted DMG, and the clean installed tree. A `deb` also needs `--control` (`dpkg-deb -e`).
- `--package NAME` picks the shipped binary when a workspace has more than one; `--feature` and `--no-default-features` are forwarded to `cargo metadata`; `--policy FILE` replaces `native-inventory.policy.json`.
- `--output` and `--notices` are created with exclusive write, so an inventory left from another build can never be mistaken for this one.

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
| `crates.runtime` | Per crate: licence expression, the licence applied, tier, approval, notice files (name and hash), and source provision (crates.io page, archive URL and Cargo.lock checksum). |
| `crates.buildOnly` | Build scripts, build dependencies, procedural macros and what only they reach. Listed with their licences and never approved or redistributed. Dev-dependencies are not traversed. |
| `crates.firstParty` | Workspace members linked into the shell. |
| `components` | Per redistributed non-crate component: licence, approval, source provision and pinned copyright evidence. |
| `osProvided` | Components the installer relies on but does not ship (for example WebKitGTK from a `deb` dependency, WebView2, WKWebView). |
| `inputs` | SHA-256 of `Cargo.lock`, the policy file, the native binary and the bundle. |

Runtime means reachable from the shell through normal dependency edges. A procedural macro runs inside the compiler, so it and everything only it reaches is build-only. Build-script edges are build-only.

## What fails

Every problem is collected and reported together; nothing is skipped.

- A licence expression that does not parse, uses the deprecated `+` suffix, a `LicenseRef`, a `WITH` exception the policy does not tie to a licence, or names a licence outside the policy. `OR` (and the legacy `/`) may satisfy a clause with either side; `AND` needs both.
- Allowed licences are the ADR 0001 section 7 list (MIT, ISC, BSD-2-Clause, BSD-3-Clause, Apache-2.0, 0BSD) plus, for Rust crates, MPL-2.0 (unmodified), Unicode-3.0 and Zlib (ADR 0002 section 8). A crate using one of the three needs a reviewed entry; the plainest permissive option wins when a crate offers one.
- A runtime crate from a path outside the workspace, a git source, an unlisted registry, or a package missing from `Cargo.lock` or lacking its checksum.
- A runtime crate that ships no licence text and has no reviewed notice file.
- A native binary in any tree, or the bundle itself, that no reviewed component claims, or that two components claim, or one hash claimed as two components.
- A component whose copyright evidence is missing or whose hash changed, a copyleft or system-library licence with no source provision, a component that matches no file, and (AppImage only) a `share/doc/*/copyright` or `share/licenses` file that no component references.
- A nested archive other than a readable gzip member, an unreadable archive, or an unsafe file name, because binaries inside could not be inventoried.
- A `deb` dependency that is neither a reviewed OS-provided package nor a reviewed component, a reviewed OS-provided package that is not in `Depends`, or any installed tree difference without a reviewed reason.

## Policy

`native-inventory.policy.json` is the reviewed record, validated strictly (unknown keys are errors).

- `permissive`, `extended`, `copyleft` and `libraries` are the licence tiers. `libraries` (unmodified LGPL system libraries) can only be used by components built for `appimage` alone.
- `crates` are reviews pinned to an exact name and version: `applied` (the licence the crate is used under), `basis`, `unmodified: true`, and either `texts` (file name → SHA-256 of the licence text read) or a `notice` file kept under `native-inventory-notices/` for a crate that ships none. The tool prints the hashes in its failure so a reviewer can read the text and then pin it. Any new version needs a new review.
- `components` are reviewed bundle components: `files` globs (relative to the extracted trees), a `licences` expression, `copyright` evidence (`path`, `sha256`, and a `root` of `payload`, `installed` or `policy`), `source` (required for MPL and LGPL), `approval`, and `unmodified: true`. A component of `kind: launcher` is the bundle file itself (AppImage runtime, NSIS stub). `optional` skips the match-a-file check.
- `osProvided` lists what the platform provides, per format; `package` ties an entry to a `deb` `Depends` name.
- `installDifferences` gives a path glob a reason, per format, for files an installer creates.

The crate reviews shipped here were made from the real pinned Tauri graph of 2026-12-17 (`tauri =2.13.1`, `tauri-build =2.8.1`, `tauri-plugin-single-instance =2.5.5`). They are pinned to the resolved versions: when B0.7's `Cargo.lock` resolves differently, the affected crates fail with the new hashes until they are reviewed again. No bundle component is reviewed yet because no real bundle exists; until B0.7 produces one, every AppImage library, the AppImage runtime and the NSIS stub fail as unreviewed.

## Limits

- Redistributed data files without a `copyright` file cannot be tied to a component; only binaries, `share/doc/*/copyright` and `share/licenses` files are enforced. Copyright files are pinned by hash and read by a person; the tool does not parse Debian copyright licence names.
- Crate features are those of the manifest given. Metadata for a different feature set is a different inventory.
- Nothing here executes a binary, reads imports or looks for Python; the scanner does that.

## Tests

```sh
node --test scripts/native-inventory.test.mjs scripts/native-inventory-cargo.test.mjs
```

The first file uses synthetic metadata, synthetic crate sources and temporary bundle trees. The second runs the real `cargo metadata --locked` against an offline directory-source workspace (skipped when `cargo` is missing), including a drifted lock file.
