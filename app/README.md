# Static development app

This folder builds a static browser app from the committed fixture packages. Run `pnpm install --frozen-lockfile`, `pnpm gen`, `pnpm build`, then open `dist/index.html` directly in Chromium. The catalogue lists the 8 and 60 question development fixtures. This is a development catalogue and does not yet provide an exam sitting.

`pnpm build:release` builds the release variant. It fails before writing anything unless every type role resolves to a vendored WOFF2 face whose bytes match `src/assets/fonts/fonts.json` (ADR 0002 section 6). It also leaves out the gallery and the development fixtures. `APCY_BUILD_OUT=<dir>` writes either build somewhere other than `dist/`.

## Tokens, fonts, icons and primitives (#73)

- `src/styles/tokens.ts` lists every colour, type role, size and spacing token, each with the requirement, decision or ruling it comes from. `pnpm gen` writes `src/styles/tokens.css` from it. `src/styles/tokens.test.ts` checks every id against `specs/ui` and every measured value against its tolerance.
- `src/assets/fonts/` holds the vendored faces; see its README. `src/styles/fonts.css` is generated from the manifest. `node scripts/vendor-fonts.mjs --css` rewrites it.
- `src/assets/own/` holds our own SVG icons, each with a one-line function note; see its README. `pnpm gen` checks them and writes `src/assets/generated/icons.ts`, which is not committed.
- `src/components/` holds the shared primitives: pill, text, tool and icon buttons; checkbox; R2 separator; popover; dropdown menu; and modal dialog with scrim and focus trap. The focus ring is in `src/styles/base.css`.
- A development build also writes `dist/gallery.html`. It shows every token, icon and primitive in its default, hover, focus, pressed and disabled states, plus live samples. It uses the same policy as the app and its own text catalogue (`src/text/gallery.ts`), so none of it reaches `app.js`. A release build leaves it out. `e2e/gallery.spec.ts` measures it against the specs and screenshots every section.

Question and answer payloads are emitted as separate classic scripts. Answers are plainly readable in `dist/exams/*.answers.js`; they are loaded only when a future results view requests them and are not secret.

## Browser tests

`pnpm build`, then `pnpm exec playwright test` runs the three projects of ADR 0002 section 7 against `dist/`: `chromium-http` and `webkit-http` run the whole suite over a static server on a free loopback port, and `chromium-file` runs only the eight specs tagged `@file`, from a copy of `dist/` in a directory whose name has a space and a non-ASCII character, with every non-`file:` request aborted and recorded. Install the browsers once with `pnpm exec playwright install chromium webkit` (Playwright 1.66.0).

Output (traces, screenshots, the HTML and JSON reports, the requirement-coverage report) goes to `$APCY_E2E_OUT`, by default a fresh directory under the system temp directory; nothing is written into the repository. After a run, `APCY_E2E_OUT=<dir> node e2e/write-coverage.mjs` writes `requirement-coverage.json` and `node e2e/summarize.mjs` writes `summary.md`.

What the suite covers today, and what it does not:

- The eight file-mode checks run against the real built app, but three exercise only what is built. The app has no exam-selection screen, results view or storage adapter, so questions are loaded by a script tag the test injects (the built payload, not the app's loader), "answers are not loaded before results" asserts that nothing in the current app requests answers, and the storage round-trip tests the browser's `localStorage` rather than the app's own persistence. The font check loads every vendored face by its relative URL from both `index.html` and `gallery.html`. It checks that each stylesheet source is a relative WOFF2 URL with no `local()`, and that no font request leaves `fonts/`.
- `expectBox`, `expectStyle`, `expectPixel` and `checkRequirement` read the certified specs in `specs/ui`. `APCY_REQUIREMENTS_DIR` names another directory; the self-tests use synthetic fixtures under `e2e/fixtures/`. `expectBox` also takes px-wh records ([width, height]). `expectStyle` and `expectPixel` compare hex-rgb records per channel. `checkRequirement` records a check of a requirement, a decision (`DEC-nn`) or a ruling (`R2`) that has no single value. Each helper fails if the id is not defined. Gallery tests carry their ids as tags. The helpers and report apply numeric or string overrides from `decisions.md` in that directory. Use a fenced YAML list as below. Each id must exist in the requirements and may be overridden once.

~~~yaml requirements
- {decision: DEC-01, id: FIXTURE-BOX, property: width, value: 104, tolerance: 2}
~~~

- Playwright's WebKit is not desktop evidence. The Tauri desktop smoke is B0.7.

Seeded failures: `APCY_E2E_SEED_FAILURE=<project>` makes the named project fail (the workflow offers it as a manual input), and `APCY_E2E_SEED_NINTH=1` registers a ninth, untagged spec that `chromium-file` must not run (checked by `scripts/e2e-projects.test.ts`).

## Desktop builds

Run these commands from `app/` with Node 26.15.0, pnpm 12.29.0 and rustup. Install the native build prerequisites for the platform. Linux needs a C/C++ toolchain, pkg-config, WebKitGTK 4.1 and GTK 3 development files, librsvg, Ayatana AppIndicator and patchelf. Windows needs MSVC and WebView2. macOS needs Xcode command-line tools and both Rust targets for the universal build.

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm desktop:dev-build
pnpm desktop:check-locks
```

The development build embeds both fixtures in `src-tauri/target/release/practice-exam` (`.exe` on Windows). Its profile is `dev.apcyprep.practice.dev`. Run Linux tests inside a D-Bus session so the single-instance guard works. The build reads Rust 1.100.1 from `src-tauri/rust-toolchain.toml` and generates the platform icons from `src/assets/own/app-icon.svg`. Keep the generated icons, schemas and Cargo output out of git.

`pnpm test:desktop` runs the config, release-content, no-Python, [native inventory](scripts/native-inventory.md) and [WebDriver harness](desktop-smoke/README.md) tests. Run `xvfb-run -a dbus-run-session -- pnpm desktop:smoke` on Linux after the development build to exercise the actual application. Some tests require platform tools and report a skip when absent. `pnpm desktop:check-locks` seeds both lockfiles in a temporary copy. It runs both frozen installs and checks for Cargo's specific rejection of drift through both Tauri invocations. Run `cargo test --locked --release` from `src-tauri/` after building the assets and icons to test the navigation and export rules.

### Packaging and verification

`pnpm build:release` cleans `dist/` and writes an empty catalogue until #96 supplies real exams. The current UI reports that the empty catalogue is invalid. Run `pnpm build` to restore the development catalogue.

`pnpm desktop:build` rebuilds release content, rejects fixtures, gallery files and source maps, checks the desktop config and web assets, then invokes the pinned Tauri CLI. It produces Linux deb and AppImage bundles, an ad-hoc signed universal macOS DMG, or a per-user Windows NSIS installer under the release target's `bundle/` folder. The release profile is `dev.apcyprep.practice`.

For distribution, set `APCY_RUST_NOTICES` to the independent inventory's Rust notices file outside `dist/` before running `pnpm desktop:build`. The build appends it to the web notices in `THIRD-PARTY-LICENSES.txt` and includes that file as an installer resource. Without this input the build is for local packaging tests only. Compare the embedded notices with the approved final inventory before publishing.

Scan the standalone executable and each final artifact in an isolated job. Use the **packaged executable** for each bundle scan. Linuxdeploy can change the AppImage executable's library search path, and signing can change the macOS executable. The clean installed tree must come from the same installer. Supply the generated NSIS script with `--nsis` on Windows. Use a separate report path for each artifact.

```sh
node scripts/check-no-python.mjs --native "$BUILD_BINARY"
node scripts/check-no-python.mjs --native "$PACKAGED_BINARY" --bundle "$BUNDLE" \
  --installed "$INSTALLED" --inventory "$INVENTORY" --report "$REPORT"
node scripts/check-no-python.mjs --verify "$REPORT" --native "$PACKAGED_BINARY" --bundle "$BUNDLE"
```

The scanner needs readelf, dpkg-deb, unsquashfs and bsdtar on Linux, otool, plutil, hdiutil and ditto on macOS, and 7z and llvm-readobj on Windows. The inventory must provide runtime names, binary SHA-256 hashes mapped to components, and reasons and exact hashes for any installation differences. An installer build alone does not establish licence approval or verify the installed tree.

Before shipping, run the [ADR 0002](../docs/decisions/0002-tauri-desktop-shell.md) smoke and blob navigation cases on each platform. The extra response policy that blocks blob documents currently covers WebKitGTK. WebView2 and WKWebView still require platform verification.
