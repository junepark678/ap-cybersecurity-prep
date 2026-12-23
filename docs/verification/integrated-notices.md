# Integrated third-party notice review

The offline review on 2026-12-24 found no missing or stale attributions in
the checked inventory. Existing notices remain unchanged.

## Coverage

- `NOTICE.md` covers web packages, four app font families, three print font
  families, Linux AppImage packages, WebKitGTK/Flite attribution and pinned
  AppImage runtime components. The in-app catalogue uses
  `app/src/screens/more/licences.ts` and `app/src/text/catalogue.ts`.
- The face manifest in `app/src/assets/fonts/fonts.json` was checked with
  each family's OFL text. The four
  Fontsource releases are Roboto 5.3.1, Noto Serif 5.3.1, Roboto Mono 5.3.1,
  and Noto Sans Math 5.3.1.
- The print OTFs in `tools/apcy/pdf/fonts/` include Source Code Pro 2.042,
  Source Sans 3 3.052 and Source Serif 4 4.005. Their Adobe copyright
  statements and OFL 1.1 text are in `OFL.txt`.
- The runtime notice table covers the following dependencies from
  `app/package.json` and `app/pnpm-lock.yaml`. These include ajv 8.20.0, fast-deep-equal 3.1.3,
  fast-uri 3.1.9, json-schema-traverse 1.0.0, orderedmap 2.1.1, preact
  11.3.0, prosemirror-commands 1.7.2, prosemirror-history 1.5.3,
  prosemirror-keymap 1.2.3, prosemirror-model 1.25.13, prosemirror-state
  1.4.4, prosemirror-transform 1.13.0, prosemirror-view 1.44.4,
  require-from-string 2.0.2, rope-sequence 1.3.4, and w3c-keyname 2.2.8.
- The graphing code in `app/src/calculator/plot/` and the expression
  parser and evaluator in the same calculator directory are first-party
  code. The application declares no separate graphing runtime dependency.
- The generated `THIRD-PARTY-LICENSES.txt` covers the bundled web runtime.
  Native packages have separate attribution inventories under
  `app/scripts/native-inventory-notices/`, `app/scripts/desktop-alpine/`
  and `NOTICE.md`, including `desktop-alpine/runtime-policy.json`.

## Reproducible local checks

Run these commands from the repository root with `A` and `B` set to the
two independent candidate build directories.

```sh
git status --short
node -e "const p=require('./app/package.json'); console.log(p.dependencies)"
rg -n '^  (ajv|fast-deep-equal|fast-uri|json-schema-traverse|orderedmap|preact|prosemirror-commands|prosemirror-history|prosemirror-keymap|prosemirror-model|prosemirror-state|prosemirror-transform|prosemirror-view|require-from-string|rope-sequence|w3c-keyname)@' app/pnpm-lock.yaml
rg -n 'PACKAGE_NOTICES|FONT_NOTICES' app/src/screens/more/licences.ts
rg -n '"(package|version|copyright|licence)"' app/src/assets/fonts/fonts.json
find tools/apcy/pdf/fonts app/src/assets/fonts -type f
rg -n 'calculator/plot|../calculator/plot' app/src
cmp "$A/dist/THIRD-PARTY-LICENSES.txt" "$B/dist/THIRD-PARTY-LICENSES.txt"
diff -qr "$A/dist/fonts" "$B/dist/fonts"
```
