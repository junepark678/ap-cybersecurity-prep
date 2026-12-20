# Vendored fonts

The release build ships these WOFF2 files and nothing else for type (ADR 0002 section 6). `fonts.json` records, for
each face, its file, weight, style, unicode-range, SHA-256, size, the version and family in its name table, and the
number of characters it maps. It also records the package release, with its npm integrity, the licence and the
licence file. `scripts/fonts.mjs` checks all of this on every build. A release build stops before writing anything
if a role has no matching face (`node scripts/build.mjs --release`, tested in `scripts/fonts.test.ts`).
`src/styles/fonts.css` is generated from the manifest. Each face is loaded by a relative URL: no `local()`, no
system face ahead of ours, and no `data:` URI.

| Role | Family | Faces | Decision | Licence |
|---|---|---|---|---|
| Interface (`--font-ui`) | Roboto | 400, 500, 700 | DEC-04 | OFL-1.1 (`roboto/OFL.txt`) |
| Reading (`--font-reading`) | Noto Serif | 400 and 700, upright and italic | DEC-05 | OFL-1.1 (`noto-serif/OFL.txt`) |
| Code (`--font-code`) | Roboto Mono | 400, 700 | DEC-06 | OFL-1.1 (`roboto-mono/OFL.txt`) |
| Symbols (`--font-symbols`) | Noto Sans Math | 400 | ours, B0.4 | OFL-1.1 (`noto-sans-math/OFL.txt`) |

**Source.** Every file is copied unchanged from the `@fontsource/<family>` 5.3.1 npm release named in `fonts.json`.
Those packages repackage the upstream OFL builds. To refresh them, unpack each tarball (`npm pack`, then `tar -xzf`
into `<dir>/<package>/`) and run `node scripts/vendor-fonts.mjs --from <dir> <package>=<integrity>...`.

**Coverage (our decision).** Each role carries the `latin`, `latin-ext` and `greek` subsets. The reading role also
carries Noto Serif's `math` subset. None of the three families draws most arrows, relations, or set and logic
operators. The ADR rules out a system symbol font, so every role's stack continues with Noto Sans Math, then a generic
family. The browser downloads that face only when a page uses a character the role's family lacks.

Noto Sans Math is also the face of every formula in schema-v2 content (ADR 0005). Its OpenType MATH table sizes the
fractions, radicals, scripts and stretchy fences that the engine lays out as MathML.

The package stylesheet for Noto Sans Math declares only a Latin unicode-range, although the file maps about 3,000
characters. For that face we therefore take the range from the font's own character map. A student's text in
another script may still fall back to system fonts, as the ADR allows.

The repository's Source Serif 4, Source Sans 3 and Source Code Pro (`tools/apcy/pdf/fonts`) are used by the PDF
tooling. They are not used here, because DEC-04 to DEC-06 name the families above. Those fonts also lack the set and
logic operators.
