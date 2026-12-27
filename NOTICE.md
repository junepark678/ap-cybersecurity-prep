# Third-party notices

This inventory covers what ships in the two apps, the Linux AppImage and the
Android APK, and the fonts of the printed materials. It excludes development and
build tools.

For the full library and app font notices, in the desktop app open **More →
Help → Licences → Read the full licence notices**. The
[web build](app/scripts/build.mjs) writes the same text to
`app/dist/THIRD-PARTY-LICENSES.txt`. The print fonts have a
[separate notice](tools/apcy/pdf/fonts/OFL.txt).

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
musl, WebKitGTK, GTK, GLib, Mesa and their runtime dependencies. The AppImage
contains the package versions, source recipe commits and licence declarations in
`usr/share/doc/practice-exam/ALPINE-PACKAGES.tsv`, with the standard SPDX texts
and package-supplied notices alongside it. The web and locked Rust crate notices
are in `THIRD-PARTY-LICENSES.txt`. The program also links the Rust standard
library 1.100.1 (MIT OR Apache-2.0, The Rust Project contributors), whose texts
are in the same file. The files `libgallium-*.so` and `libflite*.so.1` in
`usr/lib` hold no code of Mesa or Flite: they are empty libraries of this program
with the names that other libraries link. The native review and release checks are recorded in [ADR 0002](docs/decisions/0002-tauri-desktop-shell.md).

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

## Android app

The APK holds the Trainer only. It ships the web app libraries and app fonts
listed above, the Rust crates built for its two targets, and the Java and
Kotlin libraries below. It takes no Google Play services, Firebase or Play
library.

In the app, **Settings**, **Licences** names each of them and shows its licence
text, without a network. The texts are part of the Trainer's files. The build
takes those of the Rust crates from the sources that Cargo fetched, and those of
the Java and Kotlin libraries from
[the files they bring along](app/scripts/android/apk-library-licences.json) and
the Apache License below. A package without a text stops the build.

The APK's Rust code links the Rust standard library 1.100.1
(MIT OR Apache-2.0, The Rust Project contributors), with the crates built into
that library.

[The crate list](app/scripts/android/apk-crates.txt) names every Rust crate in
the APK, its version and the licence used. To write their licence texts, run in
`app/`:

```sh
node scripts/native-inventory-rust-notices.mjs --manifest src-tauri/Cargo.toml \
  --target aarch64-linux-android --target x86_64-linux-android --output FILE
```

The libraries below are under the
[Apache License 2.0](app/scripts/android/Apache-2.0.txt).
`jackson-core` also carries parts of FastDoubleParser
([MIT](app/scripts/android/FastDoubleParser-MIT.txt), 2023 Werner
Randelshofer), of fast_float and fast_double_parser (Apache-2.0, Daniel Lemire
and the fast_float authors) and of a big-integer multiplication
(BSD-2-Clause, Tim Buktu). The Kotlin code that the `tauri` and `wry` crates add to
the app is covered by those crates' rows. [The library
list](app/scripts/android/apk-libraries.txt) holds the same names.
[The script](app/scripts/android/apk-dependencies.mjs) writes both lists.

| Group | Libraries and versions | Licence | Copyright holders |
| --- | --- | --- | --- |
| `androidx.activity` | `activity-compose` 1.13.1, `activity-ktx` 1.13.1, `activity` 1.13.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.annotation` | `annotation-experimental` 1.4.1, `annotation-jvm` 1.10.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.appcompat` | `appcompat-resources` 1.7.1, `appcompat` 1.7.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.arch.core` | `core-common` 2.2.0, `core-runtime` 2.2.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.autofill` | `autofill` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.cardview` | `cardview` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.collection` | `collection-jvm` 1.6.0, `collection-ktx` 1.6.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.compose.animation` | `animation-android` 1.13.1, `animation-core-android` 1.13.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.compose.foundation` | `foundation-android` 1.13.1, `foundation-layout-android` 1.13.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.compose.material3` | `material3-android` 1.5.0, `material3-ripple-android` 1.5.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.compose.material` | `material-ripple-android` 1.13.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.compose.runtime` | `runtime-android` 1.13.1, `runtime-annotation-android` 1.13.1, `runtime-retain-android` 1.13.1, `runtime-saveable-android` 1.13.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.compose.ui` | `ui-android` 1.13.1, `ui-geometry-android` 1.13.1, `ui-graphics-android` 1.13.1, `ui-text-android` 1.13.1, `ui-unit-android` 1.13.1, `ui-util-android` 1.13.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.concurrent` | `concurrent-futures` 1.1.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.constraintlayout` | `constraintlayout-solver` 2.0.1, `constraintlayout` 2.0.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.coordinatorlayout` | `coordinatorlayout` 1.1.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.core` | `core-ktx` 1.19.0, `core-viewtree` 1.0.0, `core` 1.19.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.cursoradapter` | `cursoradapter` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.customview` | `customview-poolingcontainer` 1.0.0, `customview` 1.1.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.documentfile` | `documentfile` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.drawerlayout` | `drawerlayout` 1.1.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.dynamicanimation` | `dynamicanimation` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.emoji2` | `emoji2-views-helper` 1.7.0, `emoji2` 1.7.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.fragment` | `fragment` 1.5.4 | Apache-2.0 | The Android Open Source Project |
| `androidx.graphics` | `graphics-path` 1.1.0, `graphics-shapes-android` 1.0.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.interpolator` | `interpolator` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.legacy` | `legacy-support-core-utils` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.lifecycle` | `lifecycle-common-java8` 2.10.0, `lifecycle-common-jvm` 2.10.0, `lifecycle-livedata-core-ktx` 2.10.0, `lifecycle-livedata-core` 2.10.0, `lifecycle-livedata` 2.10.0, `lifecycle-process` 2.10.0, `lifecycle-runtime-android` 2.10.0, `lifecycle-runtime-compose-android` 2.10.0, `lifecycle-runtime-ktx-android` 2.10.0, `lifecycle-viewmodel-android` 2.10.0, `lifecycle-viewmodel-ktx` 2.10.0, `lifecycle-viewmodel-savedstate-android` 2.10.0, `lifecycle-viewmodel` 2.10.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.loader` | `loader` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.localbroadcastmanager` | `localbroadcastmanager` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.navigationevent` | `navigationevent-android` 1.1.0, `navigationevent-compose-android` 1.1.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.print` | `print` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.profileinstaller` | `profileinstaller` 1.4.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.recyclerview` | `recyclerview` 1.1.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.resourceinspection` | `resourceinspection-annotation` 1.0.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.savedstate` | `savedstate-android` 1.5.0, `savedstate-compose-android` 1.5.0, `savedstate-ktx` 1.5.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.startup` | `startup-runtime` 1.1.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.tracing` | `tracing` 1.2.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.transition` | `transition` 1.5.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.vectordrawable` | `vectordrawable-animated` 1.1.0, `vectordrawable` 1.1.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.versionedparcelable` | `versionedparcelable` 1.1.1 | Apache-2.0 | The Android Open Source Project |
| `androidx.viewpager2` | `viewpager2` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.viewpager` | `viewpager` 1.0.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.webkit` | `webkit` 1.14.0 | Apache-2.0 | The Android Open Source Project |
| `androidx.window` | `window-core-android` 1.5.0, `window` 1.5.0 | Apache-2.0 | The Android Open Source Project |
| `com.fasterxml.jackson.core` | `jackson-annotations` 2.15.3, `jackson-core` 2.15.3, `jackson-databind` 2.15.3 | Apache-2.0 | 2007 onwards Tatu Saloranta and the Jackson contributors |
| `com.fasterxml.jackson.datatype` | `jackson-datatype-json-org` 2.15.3 | Apache-2.0 | 2007 onwards Tatu Saloranta and the Jackson contributors |
| `com.google.android.material` | `material` 1.12.0 | Apache-2.0 | The Android Open Source Project |
| `com.google.errorprone` | `error_prone_annotations` 2.15.0 | Apache-2.0 | The Error Prone Authors |
| `com.google.guava` | `listenablefuture` 1.0 | Apache-2.0 | The Guava Authors |
| `org.jetbrains.kotlin` | `kotlin-stdlib` 2.2.20 | Apache-2.0 | JetBrains s.r.o. and Kotlin contributors |
| `org.jetbrains.kotlinx` | `kotlinx-coroutines-android` 1.9.0, `kotlinx-coroutines-core-jvm` 1.9.0, `kotlinx-serialization-core-jvm` 1.9.0, `kotlinx-serialization-json-jvm` 1.9.0 | Apache-2.0 | JetBrains s.r.o. and contributors |
| `org.jetbrains` | `annotations` 23.0.0 | Apache-2.0 | JetBrains s.r.o. |
| `org.jspecify` | `jspecify` 1.0.0 | Apache-2.0 | The JSpecify Authors |
