# Third-party notices

This inventory covers the web app’s runtime libraries and the fonts vendored
for the app and printed materials. It excludes development and build tools.

For the full library and app font notices, open **More → Help → Licences →
Read the full licence notices** in the app. The [web build](app/scripts/build.mjs)
writes the same text to `app/dist/THIRD-PARTY-LICENSES.txt`. The print fonts
have a [separate notice](tools/apcy/pdf/fonts/OFL.txt).

## Web app libraries

The build follows the runtime dependencies in [package.json](app/package.json)
and their dependencies. Versions below come from the [pnpm lockfile](app/pnpm-lock.yaml).
The last column names the file at the root of each installed package that
supplies its full notice. The [Help catalogue](app/src/screens/more/licences.ts)
lists the same packages.

| Package | Version | Licence | Copyright holders | Notice file |
| --- | --- | --- | --- | --- |
| `@tauri-apps/api` | 2.13.0 | MIT, elected from Apache-2.0 OR MIT | 2017–present Tauri Apps Contributors | `LICENSE-MIT` |
| `ajv` | 8.20.0 | MIT | 2015–2021 Evgeny Poberezkin | `LICENSE` |
| `fast-deep-equal` | 3.1.3 | MIT | 2017 Evgeny Poberezkin | `LICENSE` |
| `fast-uri` | 3.1.9 | BSD-3-Clause | 2011–2021 Gary Court, 2021–present The Fastify team | `LICENSE` |
| `json-schema-traverse` | 1.0.0 | MIT | 2017 Evgeny Poberezkin | `LICENSE` |
| `orderedmap` | 2.1.1 | MIT | 2016 Marijn Haverbeke and others | `LICENSE` |
| `preact` | 11.3.0 | MIT | 2015–present Jason Miller | `LICENSE` |
| `prosemirror-commands` | 1.7.2 | MIT | 2015–2017 Marijn Haverbeke and others | `LICENSE` |
| `prosemirror-history` | 1.5.3 | MIT | 2015–2017 Marijn Haverbeke and others | `LICENSE` |
| `prosemirror-keymap` | 1.2.3 | MIT | 2015–2017 Marijn Haverbeke and others | `LICENSE` |
| `prosemirror-model` | 1.25.13 | MIT | 2015–2017 Marijn Haverbeke and others | `LICENSE` |
| `prosemirror-state` | 1.4.4 | MIT | 2015–2017 Marijn Haverbeke and others | `LICENSE` |
| `prosemirror-transform` | 1.13.0 | MIT | 2015–2017 Marijn Haverbeke and others | `LICENSE` |
| `prosemirror-view` | 1.44.4 | MIT | 2015–2017 Marijn Haverbeke and others | `LICENSE` |
| `require-from-string` | 2.0.2 | MIT | Vsevolod Strukchinsky | `license` |
| `rope-sequence` | 1.3.4 | MIT | 2016 Marijn Haverbeke | `LICENSE` |
| `w3c-keyname` | 2.2.8 | MIT | 2016 Marijn Haverbeke and others | `LICENSE` |

## App fonts

The [font manifest](app/src/assets/fonts/fonts.json) identifies every WOFF2
file, subset, weight, style and checksum. The build copies each family’s SIL
Open Font License 1.1 and copyright notice alongside its files in `app/dist/fonts/`.

| Family | Fontsource release | WOFF2 files | Copyright | Licence and notice |
| --- | --- | --- | --- | --- |
| Roboto | `@fontsource/roboto@5.3.1` | 9 | 2011 The Roboto Project Authors | [OFL-1.1](app/src/assets/fonts/roboto/OFL.txt) |
| Noto Serif | `@fontsource/noto-serif@5.3.1` | 16 | 2022 The Noto Project Authors | [OFL-1.1](app/src/assets/fonts/noto-serif/OFL.txt) |
| Roboto Mono | `@fontsource/roboto-mono@5.3.1` | 6 | 2015 The Roboto Mono Project Authors | [OFL-1.1](app/src/assets/fonts/roboto-mono/OFL.txt) |
| Noto Sans Math | `@fontsource/noto-sans-math@5.3.1` | 1 | 2022 Google LLC. All Rights Reserved. | [OFL-1.1](app/src/assets/fonts/noto-sans-math/OFL.txt) |

## Print fonts

The [PDF tooling](docs/pdf.md) uses these OpenType files from TeX Live.
All three families share the [SIL Open Font License 1.1 and Adobe notices](tools/apcy/pdf/fonts/OFL.txt)
with the Reserved Font Name “Source”.

| Family | Version | Files in [tools/apcy/pdf/fonts](tools/apcy/pdf/fonts) | Copyright | Licence |
| --- | --- | --- | --- | --- |
| Source Code Pro | 2.042 | `SourceCodePro-Regular.otf` | 2023 Adobe | OFL-1.1 |
| Source Sans 3 | 3.052 | `SourceSans3-Regular.otf`, `SourceSans3-Bold.otf` | 2023 Adobe | OFL-1.1 |
| Source Serif 4 | 4.005 | `SourceSerif4-Regular.otf`, `SourceSerif4-RegularIt.otf`, `SourceSerif4-Semibold.otf` | 2014–2023 Adobe | OFL-1.1 |

## Linux AppImage

The x86-64 Linux AppImage bundles unmodified Alpine Linux packages including
musl, WebKitGTK, GTK, GLib, Mesa, LLVM and their runtime dependencies. The AppImage
contains the package versions, source recipe commits and licence declarations in
`usr/share/doc/practice-exam/ALPINE-PACKAGES.tsv`, with the standard SPDX texts
and package-supplied notices alongside it. The web and locked Rust crate notices
are in `THIRD-PARTY-LICENSES.txt`. The native review and release checks are
recorded in [ADR 0002](docs/decisions/0002-tauri-desktop-shell.md).

WebKitGTK links to Flite, the Carnegie Mellon speech synthesis library,
distributed under BSD-4-Clause.

This product includes software developed by Carnegie Mellon University.

## AppImage runtime

The AppImage starts from a pinned type-2 runtime, which links these
components statically. Its policy is
[runtime-policy.json](app/scripts/desktop-alpine/runtime-policy.json) in the
repository. Inside the AppImage, the notices are in
`usr/share/doc/practice-exam/appimage-runtime/`, with the same policy as
`usr/share/doc/practice-exam/appimage-runtime/components.json`.

| Component | Version | Licence |
| --- | --- | --- |
| `runtime` | fedfad5 | MIT |
| `musl libc` | 1.2.5 | MIT |
| `libfuse` | 3.15.0 | LGPL-2.1-or-later |
| `squashfuse` | 0.5.2 | BSD-2-Clause |
| `libzstd` | 1.5.6 | BSD-3-Clause |
| `zlib` | 1.3.2 | Zlib |
| `mimalloc` | 2.1.7 | MIT |
