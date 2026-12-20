# rc-2 delta re-audit: app code against the seven reference projects (Fable, dirty room) (#100)

Room: ROOM-DIRTY-AUDIT. Read-only comparison of the files that changed under
`app/` between the base and the audited commit with the seven reference
projects. Nothing in the product was changed. No reference code was built,
installed or executed; reference files were read as text only. Whether any
similarity below is lawful is the owner's decision; this report gives facts,
measurements and classes only.

Our code is quoted freely. Reference code is described in words; no reference
code block and no reference fragment longer than 12 words appears here.

## Result

| Severity | Count | Classes |
|---|--:|---|
| blocking | 0 | – |
| should-review | 1 | explanatory sentence overlap left outside the fix list |
| note | 2 | file-format routine still above the over-selecting threshold; ordinary fragments in unchanged strings |

- Nine files changed under `app/`. Against all seven projects, **37 file pairs
  are above the rc-1 threshold (43 at the base). None is concerning:** 17 are
  generic idiom and 20 are independent.
- **Longest identical run in any pair: 21 tokens** (58 at the base). It is a
  one-line timer helper already seen at rc-1, not part of the delta.
- **rc-1 finding F-08 (PNG helper) is resolved in substance.** The longest
  identical run against the reference script fell from 58 tokens to 15, and
  exact fingerprints shared with it over the affected files fell from 90 to 7.
  The checksum table loop is gone. Two pairs with that script are still above
  the threshold, with a generic-idiom verdict, so the acceptance line in #325
  ("no match above the audit's thresholds for these files") is **not met as
  worded** (note `fable-rc2-C01`).
- **rc-1 finding F-09 (three sentences) is resolved for the four strings #325
  named.** Their longest shared word run with any text in the seven projects is
  now 2 words (7, 7, 5 and 5 before). Two unchanged strings that rc-1 named
  for the same closing words still share a 5-word run (`fable-rc2-C02`).

## 1. Header

### 1.1 What was audited

| Item | Value |
|---|---|
| Repository | `junepark678/ap-cybersecurity-prep` |
| Audited commit | `d598909801a5a26adf756d07d6b09a9ea52c7618` (`integrate/rc2`) |
| Base | `7d99232099c106c4e770f6740fe7d392dbb2a47d` |
| Branch of this report | `audit/rc2-fable`, created at the audited commit |
| Scope | every file changed under `app/` in `git diff 7d99232 d598909`: 9 files, 78 insertions, 107 deletions |
| Fix issues checked | #325 (merged as `61a2bda7`); #316 for the one caption line (merged as `cadeab5d`) |
| Audit date | 2026-12-20 |

### 1.2 HEAD before and after

| Check | Value |
|---|---|
| `git rev-parse HEAD` before the audit | `d598909801a5a26adf756d07d6b09a9ea52c7618` |
| `git rev-parse HEAD` after the audit, before my commit | `d598909801a5a26adf756d07d6b09a9ea52c7618` |

HEAD did not change during the audit. The only commit on top of it adds the
three rc-2 reports.

### 1.3 References

All seven are Git checkouts under
`/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/clones/`.
Every commit equals the one in my rc-1 report, and every working tree was clean
with no untracked files. Git was used on them only to read the commit, the
tracked-file list and the status.

| Project | Path under `clones/` | Commit | Tracked files |
|---|---|---|--:|
| cyanbook | `cyanbook` | `285d22e16fcf808e5c39b0e325ef26c00796a80a` | 40 |
| digital-sat-simulator | `digital-sat-simulator` | `1209b7f751e1086b7883f360616deab68c1e59f2` | 20 |
| Digital-SAT-simulator-client | `Digital-SAT-simulator-client` | `5d8e07c5059c4ff8744cbb8a5ae8c78803291bb7` | 100 |
| SAT-Practice | `SAT-Practice` | `a867ca3908c2f686e9c3a699f73ee0473a871cfe` | 50 |
| SetExam | `SetExam` | `8b6d938cd0334924a110d1e1a3cc6758c0d7d4d9` | 162 |
| SAT-test-simulator | `SAT-test-simulator` | `10eab99040622da66c8f359ef7e48e9a04a55b1e` | 419 |
| openboard | `openboard` | `891888156367362ef1bd78ea03464253787bf3ac` | 12 |

### 1.4 Method and parameters

The scripts are the ones written for rc-1, copied unchanged, with a small
driver that restricts our side to the changed files. Method, k, window,
normalisation, exclusions on the reference side, threshold and verdict
definitions are those of `audits/code/fable-rc1.md`.

- **Tokenising.** One lexer per language family. Whitespace and comments are
  dropped. A template literal is one string token.
- **Normalisation.** *Normalised*: every identifier becomes `ID`, every string
  `STR`, every number `NUM`, every regular expression `RE`. *Exact*:
  identifiers, literals and numbers are kept verbatim.
- **Winnowing.** The minimum hash in each window of w consecutive k-grams.

  | Pass | Mode | k (tokens) | w (k-grams) | Guaranteed detection length |
  |---|---|--:|--:|--:|
  | N12 | normalised | 12 | 8 | 19 |
  | N25 | normalised | 25 | 16 | 40 |
  | X8 | exact | 8 | 6 | 13 |

- **Scores.** *Fingerprints matched*: our fingerprints that occur in any file
  of the project. *Pair containment*: shared fingerprints divided by the
  smaller of the two fingerprint sets. Every changed file was compared with
  every tokenised file of every project, across languages.
- **Threshold (unchanged, set to over-select).** A pair is listed when any of
  these holds: X8, at least 4 shared fingerprints, or containment of at least
  5% where the smaller file has at least 8 fingerprints; N25, at least 2 shared
  fingerprints; N12, containment of at least 15% with at least 3 shared
  fingerprints where the smaller file has at least 8.
- **Verdicts.** *independent*: the pair has no run of 8 identical tokens; the
  match exists only after normalisation. *generic idiom*: it has such a run,
  and every such run is language, framework, test or file-format boilerplate.
  *concerning*: a shared run that carries the reference's own names, strings,
  comments, logic or layout.
- **Reading.** For every listed pair I extracted every matched run in the
  passes that triggered it and in X8, and read our side and the reference side
  of each. For the two pairs with the SAT-Practice script I read both files'
  relevant functions in full.
- **Control.** The same driver was run on the seven pre-existing files as they
  were at the base. It reproduces the rc-1 figures for F-08 exactly (first
  pair: 54 N12 fingerprints at 22.8%, 17 under N25, 39 under X8 at 11.2%; runs
  of 58, 42, 20 and 14 tokens).
- **Sentence check (F-09).** Each changed catalogue string, before and after,
  was compared as a word sequence with every text unit (string literal,
  comment line, markup text, prose line) of every tokenised file in the seven
  projects, for the longest shared word run. Lower case, punctuation removed.

### 1.5 Our side

| File | Status | Tokens | Fingerprints N12 / N25 / X8 |
|---|---|--:|---|
| `app/desktop-smoke/png-writer.mjs` | new | 217 | 53 / 24 / 57 |
| `app/desktop-smoke/png-writer.d.mts` | new | 36 | 5 / 1 / 6 |
| `app/desktop-smoke/fake-app.mjs` | changed (caller) | 5,568 | 1,148 / 648 / 1,529 |
| `app/desktop-smoke/support.test.mjs` | changed (caller, plus a test of the writer) | 4,915 | 868 / 555 / 1,278 |
| `app/scripts/desktop-alpine/matrix/probe.mjs` | changed (caller) | 6,988 | 1,329 / 790 / 1,779 |
| `app/scripts/e2e-harness.test.ts` | changed (caller) | 1,481 | 190 / 130 / 372 |
| `app/scripts/sweep.test.ts` | changed (caller) | 3,315 | 617 / 394 / 911 |
| `app/e2e/flow-coverage.spec.ts` | changed (one identifier) | 6,214 | 741 / 666 / 1,206 |
| `app/src/text/catalogue.ts` | changed (five strings) | 2,435 | 23 / 16 / 676 |

## 2. Fingerprint results

### 2.1 Our fingerprints matched, per project

All nine changed files together. "Base" is the seven pre-existing files as
they were at the base.

| Project | N12 rc-2 | N12 base | N25 rc-2 | N25 base | X8 rc-2 | X8 base |
|---|---|---|---|---|---|---|
| cyanbook | 36/4974 (0.72%) | 39/5125 (0.76%) | 1/3224 (0.03%) | 1/3308 (0.03%) | 0/7814 (0.00%) | 0/8002 (0.00%) |
| digital-sat-simulator | 62/4974 (1.25%) | 63/5125 (1.23%) | 0/3224 (0.00%) | 0/3308 (0.00%) | 5/7814 (0.06%) | 5/8002 (0.06%) |
| Digital-SAT-simulator-client | 95/4974 (1.91%) | 99/5125 (1.93%) | 7/3224 (0.22%) | 9/3308 (0.27%) | 2/7814 (0.03%) | 2/8002 (0.02%) |
| SAT-Practice | 282/4974 (5.67%) | 368/5125 (7.18%) | 17/3224 (0.53%) | 41/3308 (1.24%) | 39/7814 (0.50%) | 122/8002 (1.52%) |
| SetExam | 257/4974 (5.17%) | 267/5125 (5.21%) | 9/3224 (0.28%) | 9/3308 (0.27%) | 19/7814 (0.24%) | 19/8002 (0.24%) |
| SAT-test-simulator | 136/4974 (2.73%) | 143/5125 (2.79%) | 19/3224 (0.59%) | 21/3308 (0.63%) | 1/7814 (0.01%) | 1/8002 (0.01%) |
| openboard | 117/4974 (2.35%) | 121/5125 (2.36%) | 0/3224 (0.00%) | 0/3308 (0.00%) | 6/7814 (0.08%) | 6/8002 (0.07%) |

Only SAT-Practice moved by more than a few fingerprints: exact fingerprints
matched fell from 122 to 39, and N25 from 41 to 17. That is the PNG code
leaving the five callers.

File pairs sharing at least one fingerprint: 854 (849 at the base). Longest
identical run in any pair: 21 tokens (58 at the base). Longest normalised run:
307 tokens, `catalogue.ts` against a SetExam data file; it is the shape
`key: 'string',` repeated, with no key or string in common, and the pair is
not above the threshold.

### 2.2 Top match for each changed file

Shared fingerprints, with pair containment in brackets.

| File | Top N12 pair | Top N25 pair | Top X8 pair | Longest identical run with any file | Pairs above threshold |
|---|---|---|---|--:|--:|
| `desktop-smoke/png-writer.mjs` | 11 (20.8%) SAT-Practice `scripts/make-icons.mjs` | 1 (4.2%) the same file | 2 (3.5%) the same file | 14 | 1 |
| `desktop-smoke/png-writer.d.mts` | 2 of 5, SAT-Practice `src/app.ts` | 0 | 0 | 0 | 0 |
| `desktop-smoke/fake-app.mjs` | 25 (2.2%) openboard `public/app.js` | 2 (3.6%) SetExam `bluebook-final-calibration.js` | 3 (1.0%) SAT-Practice `src/ui/dom.ts` | 16 | 5 |
| `desktop-smoke/support.test.mjs` | 14 (2.6%) SAT-test-simulator `src/components/ThemeEditorPage.tsx` | 3 (5.5%) SetExam `bluebook-final-calibration.js` | 4 (1.0%) SetExam `tests/session-guard.test.js` | 11 | 8 |
| `scripts/desktop-alpine/matrix/probe.mjs` | 21 (1.6%) SAT-test-simulator `src/App.tsx` | 3 (2.1%) SAT-Practice `scripts/make-icons.mjs` | 4 (1.2%) SetExam `tests/browser-smoke.html` | 21 | 5 |
| `scripts/e2e-harness.test.ts` | 12 (10.6%) SAT-Practice `tests/validation.test.ts` | 2 (1.5%) SAT-Practice `src/ui/runner.ts` | 5 (2.4%) SAT-Practice `tests/validation.test.ts` | 13 | 8 |
| `scripts/sweep.test.ts` | 15 (13.3%) SAT-Practice `tests/validation.test.ts` | 3 (0.8%) SAT-test-simulator `src/App.tsx` | 4 (4.2%) SAT-Practice `tests/answers.test.ts` | 13 | 6 |
| `e2e/flow-coverage.spec.ts` | 13 (1.8%) SAT-Practice `src/app.ts` | 3 (21.4%) Digital-SAT-simulator-client `src/main.tsx` | 3 (1.4%) SAT-Practice `tests/validation.test.ts` | 11 | 3 |
| `src/text/catalogue.ts` | 3 (13.0%) SAT-test-simulator `src/components/ThemeEditorPage.tsx` | 2 (12.5%) SAT-test-simulator `src/main.tsx` | 0 of 676 | 0 | 1 |

`png-writer.d.mts` has 5 N12 fingerprints, fewer than the 8 the threshold
requires, and shares no N25 or X8 fingerprint with any project.

## 3. Every pair above the threshold

37 pairs: SAT-Practice 13, SAT-test-simulator 9, SetExam 8,
Digital-SAT-simulator-client 5, cyanbook 2, digital-sat-simulator 0,
openboard 0. **17 generic idiom, 20 independent, 0 concerning.**

Against the base list of 43: eight pairs dropped out (four of them the callers'
pairs with the SAT-Practice script, the rest by one or two fingerprints as the
callers' import lists and test bodies shifted), and two are new (the new
writer module against the same script, and one import-list pair that gained a
second N25 fingerprint).

Scores are shared fingerprints over the smaller set. "Exact" and "Norm." are
the longest identical and the longest normalised run in tokens.

| Our file | Reference file | Trigger | N12 | N25 | X8 | Exact | Norm. | What the matched runs are | Verdict |
|---|---|---|---|---|---|--:|--:|---|---|
| `png-writer.mjs` | SAT-Practice `scripts/make-icons.mjs` | N12 | 11/53 (20.8%) | 1/24 | 2/57 | 14 | 36 | Fixed content of the PNG format: the 13-byte header fill and the closing empty chunk. See section 4. | generic idiom |
| `probe.mjs` | SAT-Practice `scripts/make-icons.mjs` | N25 | 10/237 (4.2%) | 3/142 | 2/349 | 15 | 30 | Nested row and column loop headers, in our image reader and in the row-packing loop that stayed in this file. See section 4. | generic idiom |
| `probe.mjs` | SetExam `tests/browser-smoke.html` | X8 | 9/192 | 1/143 | 4/331 | 21 | 30 | The one-line promise-around-a-timer helper (`const sleep = (ms) => new Promise(…)`); listed at rc-1, not in the delta. | generic idiom |
| `probe.mjs` | Digital-SAT-simulator-client `src/stories/Simulator.stories.tsx` | N12 | 5/25 (20.0%) | 1/13 | – | 0 | 36 | Import list. | independent |
| `probe.mjs` | SAT-test-simulator `src/App.tsx` | N25 | 21/1329 | 2/790 | – | 0 | 36 | Import list. | independent |
| `probe.mjs` | SAT-test-simulator `src/components/ThemeEditorPage.tsx` | N25 | 7/530 | 2/390 | – | 0 | 31 | Import list. | independent |
| `fake-app.mjs` | SAT-Practice `src/ui/practice.ts` | N25 | 5/404 | 2/263 | – | 8 | 35 | A loop over an array of string pairs; the 8 identical tokens are `async () => { if (!`. | generic idiom |
| `fake-app.mjs` | SetExam `bluebook-final-calibration.js` | N25 | 2/86 | 2/55 | – | 0 | 42 | Array of string pairs. | independent |
| `fake-app.mjs` | SetExam `keyboard.js` | N25 | 4/369 | 2/234 | – | 0 | 52 | Array of string pairs. | independent |
| `fake-app.mjs` | Digital-SAT-simulator-client `mocks/mockDB/exams.ts` | N12 | 5/26 (19.2%) | – | – | 0 | 31 | Object literal of `key: 'string'` entries. | independent |
| `fake-app.mjs` | SAT-test-simulator `src/constants.ts` | N12 | 6/18 (33.3%) | – | – | 0 | 21 | Object literal of `key: 'string'` entries. | independent |
| `support.test.mjs` | SetExam `tests/session-guard.test.js` | X8 | 11/246 | – | 4/421 | 9 | 26 | Assertion calls of the Node test library (`assert.deepEqual(`, `assert.equal(`). | generic idiom |
| `support.test.mjs` | SetExam `tests/spr-contract.test.js` | N12 | 6/35 (17.1%) | – | 2/85 | 9 | 19 | Assertion calls. | generic idiom |
| `support.test.mjs` | SetExam `bluebook-final-calibration.js` | N25 | 3/86 | 3/55 | 1/146 | 9 | 30 | Array of string pairs; the 9 identical tokens are a click-listener opening (`.addEventListener('click', (event) =>`). | generic idiom |
| `support.test.mjs` | SetExam `keyboard.js` | N25 | 4/369 | 2/234 | – | 0 | 30 | Array of string pairs. | independent |
| `support.test.mjs` | SetExam `data/rw2-easy.js` | N12 | 3/13 (23.1%) | – | – | 0 | 19 | Array of object literals. | independent |
| `support.test.mjs` | Digital-SAT-simulator-client `mocks/mockDB/users.ts` | N12 | 3/18 (16.7%) | – | – | 0 | 20 | Array of object literals. | independent |
| `support.test.mjs` | SAT-test-simulator `src/App.tsx` | N25 | 14/868 | 3/555 | – | 0 | 42 | Import list. | independent |
| `support.test.mjs` | SAT-test-simulator `src/constants.ts` | N12 | 6/18 (33.3%) | – | – | 0 | 25 | Array of object literals. | independent |
| `e2e-harness.test.ts` | SAT-Practice `tests/answers.test.ts` | N12, X8 | 8/45 (17.8%) | – | 4/95 | 13 | 21 | Test scaffolding of the same test library (`)).toBe(false); }); it(`). | generic idiom |
| `e2e-harness.test.ts` | SAT-Practice `tests/validation.test.ts` | X8 | 12/113 | – | 5/212 | 13 | 25 | Test scaffolding. | generic idiom |
| `e2e-harness.test.ts` | SAT-Practice `tests/expr.test.ts` | N12 | 9/44 (20.5%) | – | 2/76 | 12 | 21 | Test scaffolding (`)).toThrow(); expect(() =>`). | generic idiom |
| `e2e-harness.test.ts` | SAT-Practice `tests/routing.test.ts` | N12 | 4/20 (20.0%) | – | 1/68 | 11 | 21 | The test library's import line and `describe`/`it` openings. | generic idiom |
| `e2e-harness.test.ts` | SAT-Practice `src/ui/runner.ts` | N25 | 6/190 | 2/130 | – | 8 | 30 | Import list; the 8 identical tokens are an empty string-array declaration (`: string[] = [];`). | generic idiom |
| `e2e-harness.test.ts` | SAT-Practice `src/ui/settings.ts` | N25 | 8/190 | 2/130 | – | 0 | 32 | Import list. | independent |
| `e2e-harness.test.ts` | cyanbook `scripts/createJSONSchemas.ts` | N12 | 4/25 (16.0%) | 1/14 | – | 8 | 28 | Import list; the 8 identical tokens open a `for … of` loop over name pairs. | generic idiom |
| `e2e-harness.test.ts` | Digital-SAT-simulator-client `src/stories/Simulator.stories.tsx` | N12 | 5/25 (20.0%) | – | – | 0 | 22 | Import list. | independent |
| `sweep.test.ts` | SAT-Practice `tests/answers.test.ts` | N12, X8 | 10/45 (22.2%) | – | 4/95 | 13 | 32 | Test scaffolding. | generic idiom |
| `sweep.test.ts` | SAT-Practice `tests/validation.test.ts` | X8 | 15/113 | – | 4/212 | 13 | 32 | Test scaffolding. | generic idiom |
| `sweep.test.ts` | SAT-Practice `tests/routing.test.ts` | N12 | 3/20 (15.0%) | – | 1/68 | 12 | 17 | The test library's import line. | generic idiom |
| `sweep.test.ts` | SAT-Practice `src/app.ts` | N25 | 14/617 | 2/394 | – | 0 | 28 | Import list. | independent |
| `sweep.test.ts` | SAT-test-simulator `src/App.tsx` | N25 | 11/617 | 3/394 | – | 0 | 30 | Import list. | independent |
| `sweep.test.ts` | cyanbook `scripts/createJSONSchemas.ts` | N12 | 4/25 (16.0%) | – | – | 0 | 22 | Import list. | independent |
| `flow-coverage.spec.ts` | SAT-test-simulator `src/App.tsx` | N25 | 6/741 | 3/666 | – | 10 | 36 | Import list; the 10 identical tokens are the four choice letters as an array (`(['A', 'B', 'C', 'D']`). | generic idiom |
| `flow-coverage.spec.ts` | SAT-test-simulator `src/components/ThemeEditorPage.tsx` | N25 | 4/530 | 2/390 | – | 0 | 31 | Import list. | independent |
| `flow-coverage.spec.ts` | Digital-SAT-simulator-client `src/main.tsx` | N25 | 2/21 | 3/14 (21.4%) | – | 0 | 35 | Import list. | independent |
| `catalogue.ts` | SAT-test-simulator `src/main.tsx` | N25 | 2/23 | 2/16 (12.5%) | – | 0 | 48 | A run of `key: 'string',` entries against a run of the same shape; no key or string in common. | independent |

The only lines of the delta that reach this table are in the first two rows.
Every other row is a pair that was above the threshold at the base for the
same reason and still is, or moved across it by one fingerprint.

## 4. rc-1 finding F-08: the PNG helper

**Resolved in substance. The acceptance line of #325 is not met as worded.**

### 4.1 Measurements against SAT-Practice `scripts/make-icons.mjs`

| Our file | Base: N12 / N25 / X8 shared | Base: longest identical run | rc-2: N12 / N25 / X8 shared | rc-2: longest identical run | Above threshold at rc-2 |
|---|---|--:|---|--:|---|
| `scripts/desktop-alpine/matrix/probe.mjs` | 54 (22.8%) / 17 / 39 (11.2%) | 58 | 10 (4.2%) / 3 / 2 (0.6%) | 15 | yes, N25 (3 shared; the line is 2) |
| `desktop-smoke/fake-app.mjs` | 23 (9.7%) / 4 / 13 (3.7%) | 32 | 2 / 0 / 1 | 10 | no |
| `desktop-smoke/support.test.mjs` | 24 (10.1%) / 5 / 13 (3.7%) | 32 | 4 / 0 / 1 | 11 | no |
| `scripts/e2e-harness.test.ts` | 12 (5.6%) / 2 / 17 (4.9%) | 41 | 1 / 0 / 0 | 0 | no |
| `scripts/sweep.test.ts` | 5 (2.1%) / 0 / 8 (2.3%) | 16 | 0 / 0 / 1 | 9 | no |
| `desktop-smoke/png-writer.mjs` (new) | – | – | 11 (20.8%) / 1 / 2 (3.5%) | 14 | yes, N12 (the line is 15% with 3 shared) |
| **Exact fingerprints shared, all files** | **90** | | **7** | | |

### 4.2 What was read

Our new module (`app/desktop-smoke/png-writer.mjs`, 30 lines) and the
reference script's writer were read side by side.

- **Gone:** the checksum table loop and the checksum function, which gave the
  58-token and 42-token runs. Our module imports the runtime's own checksum and
  compression functions and has no checksum code of its own.
- **Different:** chunk framing. Ours builds each chunk as one allocated record
  and writes length, tag, payload and checksum at offsets; the reference joins
  four separate buffers. Ours takes prepared scanlines and a channel count; the
  reference packs pixels itself. Function, parameter and local names differ
  (`pngChunk`, `pngFromScanlines`, `imageHeader`, `signature` written as a hex
  string). The signature is spelled differently on the two sides.
- **Still shared in the writer:** the header chunk's fixed layout, at
  `png-writer.mjs:18–24` (allocate 13 bytes, width at offset 0, height at
  offset 4, bit depth 8, then the colour type). After normalisation this is a
  36-token run; its longest identical piece is 8 tokens (`= Buffer.alloc(13);`).
  And the closing empty chunk at `png-writer.mjs:28–29`, 14 identical tokens
  (`('IEND', Buffer.alloc(0)), ]);`). Both are dictated by the file format: the
  header has exactly those fields at those offsets, and the last chunk has that
  name and no data.
- **Still shared in the probe:** a nested loop header over rows and columns
  (`for (let y …) { for (let x …`), 15 identical tokens, at
  `probe.mjs:68–69`. That is in our reader of a different image format, not in
  a PNG writer. A second, normalised-only match (23 tokens under N12) is the
  row-buffer allocation and row loop of the packing function that stayed in
  `probe.mjs`, which now calls the shared module to do the writing.

Verdict for both pairs: **generic idiom** (file-format constants and standard
raster loops). No run carries the reference's names, strings, comments or
logic. For scale: 14 and 15 tokens are below the 16-token maximum that the
rc-1 main report recorded for ordinary boilerplate, and far below the 33-token
browser-API guard it accepted in the app's own code.

### 4.3 Why the threshold is still crossed

`png-writer.mjs` is 217 tokens long and has 53 N12 fingerprints. A file that
small, whose whole job is to lay out one fixed header and three chunks, cannot
avoid sharing a fifth of its normalised fingerprints with any other writer of
the same format. The threshold was set to over-select, and the verdict is what
the reading gives. Whether the acceptance line should be read as "no pair
above the threshold" or "no pair above it that is not generic idiom" is the
orchestrator's decision.

## 5. rc-1 finding F-09: the three sentences

**Resolved for the four strings #325 named.**

Longest word run shared with any text unit in any of the seven projects:

| String | Line | Before | After | Verdict |
|---|---|--:|--:|---|
| `helpToolsBody`, second sentence | `app/src/text/catalogue.ts:494` | 7 | 2 | resolved |
| `completionSaved` | `:173` | 7 | 2 | resolved |
| `attemptClockRunning` | `:238` | 5 | 2 | resolved |
| `exitClock` | `:584` | 5 | 2 | resolved |
| `saveCaption` (changed for #316) | `:26` | 2 | 2 | no overlap before or after |

The control run on the base text reproduces the rc-1 figures (7, 7 and 5).
The delta adds four comment lines of 20 characters or more under `app/`; none
occurs in any of the seven projects (plain text search).

Not changed: `homeSaveRetried` at `app/src/text/catalogue.ts:204` and
`resultsSaved` at `:329`. rc-1 F-09 named them for "the same closing words";
#325 did not list them. Each still ends with a 5-word run ("are saved on this
device") that also occurs in SetExam `bluebook-exam-finalization.js:56`.
Finding `fable-rc2-C02`.

## 6. Findings

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| fable-rc2-C01 | note | file-format routine, generic idiom, still above the over-selecting threshold | `app/desktop-smoke/png-writer.mjs:18–24`, `:28–29`; `app/scripts/desktop-alpine/matrix/probe.mjs:68–69` and the row loop of its `encodePng` | SAT-Practice `scripts/make-icons.mjs`, its writer function and nested pixel loops | `png-writer.mjs`: 11 of 53 N12 fingerprints (20.8%), 1 N25, 2 X8, longest identical run 14 tokens. `probe.mjs`: 3 N25 fingerprints, longest identical run 15 tokens. At the base: 58 tokens, 39 X8 fingerprints. | The rc-1 finding is fixed in what mattered: there is one writer, it has no checksum code, its framing and names are its own, and the longest literal match is a quarter of what it was. What still matches is the fixed header layout and end chunk of the format, and a plain rows-and-columns loop. Two pairs therefore remain above the threshold with a generic-idiom verdict, and #325's acceptance line, read literally, is not met. Nothing further needs to change in the code unless the owner wants the line met literally; in that case the header fill and the final chunk would have to be expressed in a different shape, which the format leaves little room for. |
| fable-rc2-C02 | should-review | explanatory sentence overlap, left outside the fix list (rc-1 F-09) | `app/src/text/catalogue.ts:204` `homeSaveRetried`; `app/src/text/catalogue.ts:329` `resultsSaved` | SetExam `bluebook-exam-finalization.js:56` | 5-word shared run at the end of each string; unchanged since rc-1. The four fixed strings are at 2. | Two more catalogue sentences end with the same five words about where answers are kept that `completionSaved` used to end with. rc-1 named both lines in F-09; the fix issue listed only the first four strings, so these were not touched. The phrase is a plain statement of fact and may be independent. If the owner wants F-09 closed completely, reword the closing clause of both strings in the catalogue's own voice, as was done at `:173`. I supply no wording. |
| fable-rc2-C03 | note | ordinary fragments in unchanged strings | `app/src/text/catalogue.ts:545`, `:546` (the four choice letters as a list); `:49`, `:248`, `:492` | SAT-test-simulator item bank and saved records (data files, not program text) | 5-word runs; 7 strings in the whole catalogue have a run of 5 or more (11 at the base) | The sentence check at rc-2 reads every text unit of every project, including the question bank that rc-1's label check left out. Against that wider text, five unchanged strings share a 5-word run with question or record text: the list of choice letters, and everyday fragments. None is in a changed line and none matches program text. Listed so the count of 7 is accounted for: these five and the two in C02. |

## 7. Status of the filed rc-1 findings in this area

| rc-1 finding | Status at rc-2 | New measurement |
|---|---|---|
| F-08, PNG helper in developer tooling (should-review) | **resolved in substance**; two generic-idiom pairs remain above the threshold, so #325's acceptance line is not met as worded | longest identical run 58 → 15 tokens; exact fingerprints shared with the reference script 90 → 7; pairs with it above the threshold 5 → 2 |
| F-09, three explanatory sentences (should-review) | **resolved for the four named strings**; two unchanged strings named at rc-1 remain | shared word runs 7, 7, 5, 5 → 2, 2, 2, 2; `:204` and `:329` still 5 |

## 8. What I could not do

- Only the nine changed files were fingerprinted. The rest of `app/` is
  unchanged since the base and was not re-run.
- Names, data schemas, style sheets and assets were not re-compared: the delta
  adds one module with two exported functions and changes no schema, style
  sheet or asset. The two new exported names (`pngChunk`, `pngFromScanlines`)
  occur in none of the seven projects (plain text search).
- I did not check that the new writer's output is byte-identical to the old
  helpers' or run its test; that is a functional question outside this audit.
- No release bundle or AppImage was built or read for rc-2.
- The other auditor's reports were not read.
