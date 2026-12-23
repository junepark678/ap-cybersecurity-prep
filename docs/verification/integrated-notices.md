# Integrated third-party notice review

Offline inventory reviewed for the integrated web app and existing repository
notices on 2026-12-24. No notice attribution was found to be missing or stale;
no notice or generated artifact was changed.

## Coverage checked

- `NOTICE.md`: runtime web packages, four app font families, three print font
  families, Linux AppImage packages, WebKitGTK/Flite attribution, and pinned
  AppImage runtime components.
- `app/src/screens/more/licences.ts` and `app/src/text/catalogue.ts`: the
  in-app runtime package and font notice catalogue.
- `app/src/assets/fonts/fonts.json` and each family `OFL.txt`: app font
  versions, file manifest, and complete font licence notices. The four
  Fontsource releases are Roboto 5.3.1, Noto Serif 5.3.1, Roboto Mono 5.3.1,
  and Noto Sans Math 5.3.1.
- `tools/apcy/pdf/fonts/OFL.txt` and the vendored OTF files: Source Code Pro
  2.042, Source Sans 3 3.052, and Source Serif 4 4.005, with their Adobe
  copyright statements and OFL 1.1 text.
- `app/package.json` and `app/pnpm-lock.yaml`: the web runtime dependency
  closure represented in the notice table: ajv 8.20.0, fast-deep-equal 3.1.3,
  fast-uri 3.1.9, json-schema-traverse 1.0.0, orderedmap 2.1.1, preact
  11.3.0, prosemirror-commands 1.7.2, prosemirror-history 1.5.3,
  prosemirror-keymap 1.2.3, prosemirror-model 1.25.13, prosemirror-state
  1.4.4, prosemirror-transform 1.13.0, prosemirror-view 1.44.4,
  require-from-string 2.0.2, rope-sequence 1.3.4, and w3c-keyname 2.2.8.
- `app/src/calculator/plot/`, `app/src/calculator/parser.ts`, and
  `app/src/calculator/evaluator.ts`: graphing and expression implementation
  are first-party source; no separate graphing runtime package is declared.
- Read-only candidate build files: `dist/app.js`, `dist/app.css`,
  `dist/fonts/`, and `dist/THIRD-PARTY-LICENSES.txt`. The generated text file
  lists the bundled web runtime licences in plain text; it is not the source
  inventory in `NOTICE.md` and does not cover print or native bundles.
- Native build attribution remains represented by
  `app/scripts/native-inventory-notices/`, `app/scripts/desktop-alpine/`,
  `app/scripts/desktop-alpine/runtime-policy.json`, and `NOTICE.md`; those
  inventories are generated for their corresponding native packages.

## Reproducible local checks

From the repository root, these commands inspect the source inventories and
compare the generated runtime notice embedded in an existing local build:

```sh
git status --short
node -e "const p=require('./app/package.json'); console.log(p.dependencies)"
rg -n '^  (ajv|fast-deep-equal|fast-uri|json-schema-traverse|orderedmap|preact|prosemirror-commands|prosemirror-history|prosemirror-keymap|prosemirror-model|prosemirror-state|prosemirror-transform|prosemirror-view|require-from-string|rope-sequence|w3c-keyname)@' app/pnpm-lock.yaml
rg -n 'PACKAGE_NOTICES|FONT_NOTICES' app/src/screens/more/licences.ts
rg -n '"(package|version|copyright|licence)"' app/src/assets/fonts/fonts.json
find tools/apcy/pdf/fonts app/src/assets/fonts -type f
rg -n 'calculator/plot|../calculator/plot' app/src
```

The supplied candidate build was inspected read-only. Its output is generated
from application sources and is intentionally not tracked in this record.
