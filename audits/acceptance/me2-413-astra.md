# ME2.4 independent comparison · #413 and #518

**PASS #413 within scope. #518 resolved.** No open comparison blocker or new finding. SAT and BC authored material, including directions, remains with #414.

**Signed by GPT-6.3 Astra (Codex) · ROOM-DIRTY-AUDIT · 2026-12-24 KST**

**Candidate** `7ef8eb5399d71746cd1a052c64b32c868e9567c5`

## Which measurements apply

M and control N share the indexed revision and manifest SHA-256 `9daa343cf97851f3c3aa348672b3762a65ef8463cb57a4b670b8664cc3747c7d`. Both distributions and all five qualification and capture fixtures match **320/320** files without extras. I verified the three result hashes in `final-M/aggregate.json:1` covering 115 passes.

G (`81f5369f5cf1be215fb07c5b4e7b158282cc67b8`) matches its 320 recorded hashes. Both signed #413 reports agree with `audits/acceptance/recheck-me2` apart from trailing whitespace. G line references below use that directory’s `me2-413-astra.md`. Short source paths start at M’s `app/src`.

- **997/999** app files outside installed dependencies match G. Only the eye credit (`assets/own/README.md:64–65`) and schema digest (`content/generated/info.ts:5`) changed.
- **310/320** distribution files match, including the bundle, CSS, fonts and artwork. I decoded the ten changed wrappers under `dist/exams` in `catalog.js:1` and `bc-1`. Beyond hashes, only FRQ B questions 3–4 and question 4 answer material changed. All ten plan bodies match G.

## Direct checks on M

**#518.** G:31–37 and `me2-413-sol.md:16` establish removal of the 67-character SetExam match (`app.js:61,79`), zero replacement-path hits across seven pins and a mask intersection-over-union (IoU) drop from 0.8003 to 0.5117. The faceted eye credited to GPT-6 Luna at `assets/own/eye.svg:3–4` has SHA-256 `d794ee836ed4578c3900f1d2c0ef1c47d5711a2eb86fdfcf02e92839287212e5`. All four visible and hidden paths match `views-M/calculator-control.json` and occur once each in `assets/generated/icons.ts:25–26` and shipped JS. In Chromium, pressing Space twice hides and restores the result. The 24 × 24 icon crop at (1138,203) changes and returns exactly. See `calculator/ui/ExpressionRow.tsx:101–103,145–149`.

**BC.** Both `views-M/screenshots/*fonts-ready.png` frames show inline math and 4/4 BC-1 MCQ A Q1 formulas. I reproduced the dark pixel counts from G:41–48 (grayscale below 128) in the same answer crops. Chromium gave **247/505/243/497**, WebKit **256/492/243/485**. The timed proof duplicates Chromium after font readiness (`capture-M/tests/bc-pilot.capture.ts:54,134`). First paint and native timing remain unmeasured (`styles/fonts.css:100–101`, `render/Math.css:8`).

**Tools.** Across 50 modules, 15 SAT reading modules disable both tools, 15 Math modules offer both modes and the sheet, and five BC forms follow off/graphing/graphing/off without a sheet. All 25 enabled modules clear on entry. The native BC record agrees. The SAT pilot checks switching, graphing and an eight-point fit predicting 25.5 at 4.5 (`app/e2e/sat-pilot-tools.pw.ts:47–79`). The graph captures show controls and tables but omit calculator curves.

## Residual resemblance and origins

- G:52–70 compares the seven pins in `audits/code/astra-rc1.md:21–23,187–190`. Across 92,002 pairs there was no identical code file. Longest exact runs were 31 tokens for grid styling and 24 for calculator decimal syntax (`app/src/calculator/fit/fit.ts:34` versus SetExam `spr-input.js:22`). None of 244 image or font hashes matched the 60 reference assets. The sole shared vector path in that scan is the two-segment chevron (`assets/own/chevron-down.svg:3` versus SAT-Practice `src/ui/dom.ts:63`).
- I remeasured the SAT Math and BC timed proofs. All six C0 question-view dimensions recur, including the 664 × 30 bar, 26 px number cell, 2 px divider and 49 px choices on 64 px centres. G:74–90 records seven shared testing functions. All 11 diagrams in SAT framework Appendix D, p. 206 have counterparts (IoU 0.034–0.718). The five-colour divider, local program picker and 13-entry left sheet remain distinct (`app/src/components/Separator.tsx:11–24`, `screens/frame/ReferencePanel.tsx:35–57`).
- G:92–94 covers 1,400 UI values. Longest matches were five words against the public test-day guide and six including axis placeholders against SetExam `calculator-enhancement.js:212` (`app/src/text/catalogue.ts:294,298`, `text/graph.ts:39–40`). No visible branding surfaced. The four standalone AP hits were identifiers and geometry labels.
- The 55 production calculator TS/TSX files have 13 bare imports, all Preact or hooks, and zero direct network, worker or dynamic import calls in the sampled API scan. Parsing, evaluation and fitting are local (`calculator/parser.ts:46`, `calculator/evaluator.ts:48`, `calculator/fit/fit.ts:146`). All 776 files across 16 resolved runtime packages match G. Versions, licence texts and Help entries agree for 15 MIT, one BSD-3-Clause and four OFL families with 32 verified faces (`NOTICE.md:11–49`, `app/scripts/build-app.mjs:156–197`).

**Linux x86-64.** All 17 `live-desktop-R7` checksums pass. AppImage SHA-256 is `e43fc81f0c24bc00eeef07431a48493f5a5c316c36915bc2c970834d56c49010`. I decoded 318 matching web assets in memory from `usr/bin/practice-exam`, including `app.js` at byte 6,073,169, SHA-256 `14fb760484ddaaf932594df75898c256a65d467dd6ad167b7e03c73355dfb5ac`. HTML differs only in whitespace and doctype case. The embedded combined notice matches the sidecar and begins with the web notice. I verified 229 runtime crate checksums and headings, 66 build-only versions, 114 Alpine lock rows, 27 package notices and eight runtime notices against the supplied inventories and locks (`NOTICE.md:63–85`).

I used the signed comparisons for unchanged inputs. I fetched no references and ran no product or reference code. Private screens and the deployed vendor calculator lack fresh comparison. Exact matching can miss transformations and assembled text. Authorship, upstream authenticity and legal clearance remain outside scope.
