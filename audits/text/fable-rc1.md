# Audit C0.3 — study text and framework index against the course description (rc-1, Fable)

Issue #102. Room: ROOM-DIRTY-AUDIT. Read-only comparison. This report records
locations and measurements. It proposes no wording and fixes nothing. Whether a
similarity is lawful is the owner's decision; severities below follow the rubric
in section 1.6 and are not legal conclusions.

Our text is quoted freely. Reference text appears only as shared fragments of at
most 12 words, and every such fragment is also our own text at the location
given. The report contains no reference images and no reference code blocks.

## Result in brief

| Severity | Count | Classes |
|---|--:|---|
| blocking | 1 | EK wording carried into shipped text (R5) |
| should-review | 17 | shared prose run 4 · sentence tracks source 3 · LO wording 1 · EK wording in index 1 · retold source example 3 · example selection 1 · example command arguments 1 · source examples stored in index 1 · table arrangement 1 · exhibit line format 1 |
| note | 12 | expected or term-driven matches, short runs, labels, cross-references to #103 |

- Longest shared run in any study or spec source file: 45 tokens, a list of
  objective codes in `specs/calibration.yaml:139`. Longest run of ordinary prose:
  **10 words**, `study/guides/unit-2.md:153`.
- Runs of six or more words outside terms and commands: **22** in source files
  (14 prose, 5 objective-line openers, 3 table-header rows) plus 59
  table-header rows in generated drills; **15** in study PDFs (10 prose, 5
  objective-line openers); **0** in the app bundle outside exam data.
- Paraphrase sample: 100 passages, 20 per unit. 36 independent, 24 same fact in
  a different structure, 20 partly tracking, 20 tracking. The sample is half
  risk-ranked; of the 50 random picks, 3 track, and all 3 are objective or
  knowledge paraphrases in the index or checklist.
- 40 worked examples: none retells a source example as its scenario; 8 contain
  or sit beside reused source particulars (7 findings, 1 note).
- 14 figures: none redraws a source figure; 1 visualises a source example.
- No prose exists only in a built file. Text found only in built study PDFs is
  page furniture and extraction artefacts.
- Checksums before and after are identical (section 1.2).

## 1. Header

### 1.1 What was audited

| Item | Value |
|---|---|
| Repository | `junepark678/ap-cybersecurity-prep` |
| Tag | `rc-1` |
| Commit | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| Branch of this report | `audit/102-fable`, created at `rc-1` |
| Bundle | `/home/june/.cache/apcy-rc1/release.zip` |
| AppImage | `/home/june/.cache/apcy-rc1/Practice_Exam-release-x86_64.AppImage` |

### 1.2 Checksums before and after

| Check | Before (2026-12-20T06:45:12Z) | After (2026-12-20T07:16:24Z) |
|---|---|---|
| `git rev-parse rc-1^{commit}` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| SHA-256 of `release.zip` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| SHA-256 of the AppImage | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

**The three values taken after the audit are identical to the three taken before it.**

Nothing was written into `/home/june/.cache/apcy-rc1`. Artifacts were read
through copies in a private scratch folder:

- a copy of `release.zip` (same SHA-256), unzipped to 191 files; a recursive
  comparison with the kept `release/` folder found no difference;
- a copy of the kept web build `app/release-dist`. All 32 file hashes listed in
  the kept `evidence/release-data.json` match the copy. That file's own hash
  equals the `releaseData` value in the kept `evidence/embedded-check.json`,
  which is the pipeline's record that the AppImage's native binary embeds this
  web build. The AppImage itself was hashed but not unpacked (section 11).

### 1.3 References used

| Reference | Path | SHA-256 |
|---|---|---|
| Course and exam description, PDF, 192 pages, "Effective Fall 2026" | `/home/june/Downloads/ap-cybersecurity-course-and-exam-description.pdf` | `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da` |
| Layout text extract of the same PDF | `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/ceb.txt` | `cca540e8f9e29f4eaada9f57526d525fd26616f118b1ec2056dfa2421975392c` |
| Discovery notes on the same PDF | `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/discovery-ced.md` | `21ec08c13d3cab26e50d378fcb00e43ac390d4ee6aae6313a385fbb33bb3742f` |

No clone was used. No reference code was built, installed or run. Reference
pages are cited as `pN`, the PDF page number, with the objective or knowledge
code where one applies.

### 1.4 What was compared

| Our side | Files | Words |
|---|--:|--:|
| Source: `study/` (guides, reference, glossary, checklist, plan, figures, topic drills, generated drills) | 363 | 216,700 |
| Source: `specs/framework/`, `specs/scope-boundaries.md`, `specs/exam-format.md`, `specs/calibration.yaml` | 10 | 26,400 |
| Built: study PDFs in the bundle (`release/study/`) | 136 (495 pages) | 188,600 |
| Built: app web build (`app.js`, `index.html`, `exams/*.js`, licence texts) | 38 | 260,900 |
| Built: exam PDFs in the bundle (supplementary; exam content belongs to #103) | 36 (343 pages) | 112,100 |

Out of scope here: exam questions and the question text of drills (#103), and
technical accuracy. Drill files are still measured whole in the run tables,
because the criterion asks for a figure per study file; the paraphrase review
reads drill explanations only.

### 1.5 Method and parameters

**Text extraction.** Reference: two independent extractions per page,
`pdftotext -raw` (poppler 26.09.0) and `mutool draw -F txt` (MuPDF 1.28.2). A
run is counted if it matches either. Built PDFs: `pdftotext` per page.
App bundle: files read as text; fonts, images and style sheets skipped.

**Normalization.** Applied to both sides before matching:

- Unicode NFKC, so ligatures and width variants fold.
- Lower case.
- Curly quotes folded to straight quotes. An apostrophe inside a word is
  dropped (`network's` becomes `networks`).
- All other punctuation is a word boundary and is otherwise ignored. A run can
  therefore cross commas, sentence ends, list items, table cells and line ends.
- Hyphenation. A hyphen at a line end is removed when the joined word occurs
  unbroken in the reference or in our sources; otherwise it is kept. In-word
  hyphens are measured twice, joined (`multi-factor` as one word) and split (as
  two words). The larger figure is reported.
- Markup is removed from our source files first: HTML and SVG tags and Markdown
  link targets. Link labels, headings and the `[coverage: …]` tags stay.
- Words are maximal strings of letters and digits. Numbers are words.

**Shared runs.** A suffix automaton over the reference word sequence gives, for
every position in our text, the longest word run that also occurs in the
reference. Maximal runs of 4 or more words are listed; runs of 6 or more are
counted. A run of 6 covers every shorter run inside it, so nested runs are not
double counted.

**Run classes.** Each run of 6 or more is put in one class:

| Class | Meaning | Counted as "outside terms and commands" |
|---|---|:-:|
| Cmd | command line, rule sentence in the course's rule notation, log line keys, permission letters | no |
| Term | a named thing: an act with its year, a standard, a spelled-out abbreviation, a fixed list of algorithm names; optionally with an article, a code or one adjoining word | no |
| Title | a unit or topic title used as an identifier (R5), with its number | no |
| Code | a sequence of objective, knowledge or skill codes | no |
| Hdr | a row of column labels, with any cell values that follow | yes |
| LO | an objective code followed by the opening words of our objective line | yes |
| Prose | everything else | yes |

**Statement-level measures (sections 3 and 4).** The reference's 79 objective
and 335 knowledge statements were parsed by code and page; every page agrees
with the `source_page` recorded in our framework index. Content words are the
words left after a stop list, reduced by a crude suffix stemmer. For a pair of
sentences:

- *Containment*: share of our content words that occur in the source sentence.
- *LCS*: longest common subsequence of content words, divided by our length.
  It measures shared order.
- *F*: harmonic mean of LCS over our length and LCS over the source length.
- *Run*: longest exact word run shared by the pair.
- *Share in runs ≥3* (and ≥4): share of our words that lie in a run of that
  length shared with the same-code statement.

Every passage in our text (7,440 after splitting; 2,999 guide sentences, 1,674
glossary entries, 742 drill explanations and so on) was paired with its closest
reference sentence out of 3,414.

**Paraphrase sample.** Seed 102. Twenty passages per unit: 8 guide (one per
topic alternating highest-F and random, then filled), 5 framework (the
closest objective, the 2 closest knowledge paraphrases, 2 random knowledge
paraphrases), 2 glossary, 2 drill explanations, 2 reference-sheet passages
(1 highest-F and 1 random each), 1 random checklist line. Passages under 8
words are excluded. Half the sample is risk-ranked on purpose, so its verdict
counts overstate the rate in the whole text; the random half is reported
separately. Each passage was read beside its closest source sentence and given
one verdict:

| Verdict | Meaning |
|:-:|---|
| I | Independent. No source sentence stands behind ours. |
| S | Same fact, different sentence structure or order. |
| P | Partly tracks. The clause skeleton or list order is kept and the wording changed. |
| T | Tracks. Ours follows one source sentence clause by clause in the same order, with synonym substitution or a shared run. |

### 1.6 Severity rubric

| Severity | Rule used in this report |
|---|---|
| blocking | An objective or knowledge sentence is reproduced nearly whole in shipped text, contrary to R5: a shared prose run of 10 or more words, or at least 60% of a source sentence's words in the same order together with a run of 6 or more. |
| should-review | A prose run of 6 to 9 words; a sentence that tracks a source sentence; a source illustrative example retold or its particulars reused; a source table or exhibit arrangement reused. |
| note | Expected, term-driven, short or label-only matches, and items that belong to another audit. |

R5 is applied as written: unit and topic titles may appear as identifiers, and
objective and knowledge text is always paraphrased. Constraint 7 is reflected in
the classes: commands and rule notation are kept apart from prose so the owner
can judge them as methods of operation.

## 2. Shared runs

### 2.1 Distribution

Maximal shared runs by length (hyphens split).

| Corpus | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | ≥12 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Source files (study, specs) | 3372 | 491 | 114 | 41 | 37 | 14 | 4 | 8 | 10 |
| Study PDFs | 2412 | 326 | 69 | 17 | 15 | 11 | 2 | 6 | 5 |
| App bundle, non-exam files | 36 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Exam PDFs and app exam data (#103 scope) | 2181 | 202 | 67 | 37 | 8 | 0 | 0 | 0 | 2 |

### 2.2 Source files other than drills

Columns: *Longest* is the longest shared run in the file in words, in either
hyphen mode. *Longest is* gives its class when it reaches 6. *≥6 all* counts
runs of six or more. *Outside* = Hdr + LO + Prose, the count the criterion asks
for.

| File | Words | Longest | Longest is | ≥6 all | Cmd | Term | Title | Code | Hdr | LO | Prose | Outside |
|---|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `specs/calibration.yaml` | 2043 | 45 | Code | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | **0** |
| `specs/exam-format.md` | 737 | 10 | Code | 2 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | **0** |
| `specs/framework/README.md` | 16 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `specs/framework/skills.yaml` | 475 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `specs/framework/unit-1.yaml` | 2895 | 7 | Prose | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | **1** |
| `specs/framework/unit-2.yaml` | 5094 | 7 | Term | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | **0** |
| `specs/framework/unit-3.yaml` | 5439 | 11 | Cmd | 6 | 4 | 1 | 1 | 0 | 0 | 0 | 0 | **0** |
| `specs/framework/unit-4.yaml` | 4001 | 7 | Term | 4 | 0 | 3 | 0 | 0 | 0 | 0 | 1 | **1** |
| `specs/framework/unit-5.yaml` | 5037 | 13 | Cmd | 18 | 7 | 6 | 3 | 0 | 0 | 0 | 2 | **2** |
| `specs/scope-boundaries.md` | 614 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/README.md` | 2513 | 6 | Title | 2 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-1-privacy.svg` | 82 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-2-attack-phases.svg` | 96 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-2-defense-layers.svg` | 109 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-2-library-floorplan.svg` | 114 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-3-alert-threshold.svg` | 80 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-3-arp-poisoning.svg` | 132 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-3-segments.svg` | 106 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-4-first-match.svg` | 128 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-4-password-checks.svg` | 111 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-4-salted-hashing.svg` | 125 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-5/levels.svg` | 49 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-5/permission-string.svg` | 157 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-5/public-key-flow.svg` | 140 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/assets/unit-5/traversal-climb.svg` | 155 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/checklist.md` | 1701 | 7 | LO | 6 | 0 | 0 | 1 | 0 | 0 | 5 | 0 | **5** |
| `study/glossary.md` | 21053 | 10 | Prose | 24 | 0 | 21 | 0 | 0 | 0 | 0 | 3 | **3** |
| `study/guides/README.md` | 13 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/guides/unit-1.md` | 8215 | 7 | Title | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | **0** |
| `study/guides/unit-2.md` | 9570 | 10 | Prose | 3 | 0 | 1 | 1 | 0 | 0 | 0 | 1 | **1** |
| `study/guides/unit-3.md` | 10973 | 9 | Title | 14 | 3 | 6 | 2 | 0 | 0 | 0 | 3 | **3** |
| `study/guides/unit-4.md` | 8034 | 6 | Title | 7 | 0 | 4 | 2 | 0 | 0 | 0 | 1 | **1** |
| `study/guides/unit-5.md` | 11163 | 12 | Cmd | 23 | 9 | 8 | 5 | 0 | 0 | 0 | 1 | **1** |
| `study/plan.md` | 183 | 7 | Title | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | **0** |
| `study/reference/README.md` | 15 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/reference/crypto-and-hashing.md` | 3033 | 13 | Cmd | 20 | 18 | 2 | 0 | 0 | 0 | 0 | 0 | **0** |
| `study/reference/firewall-tables.md` | 1179 | 8 | Hdr | 4 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | **2** |
| `study/reference/log-indicators.md` | 5445 | 8 | Prose | 10 | 6 | 3 | 0 | 0 | 0 | 0 | 1 | **1** |
| `study/reference/permissions.md` | 1171 | 7 | Cmd | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| **Total (39 files)** | 112196 | | | 154 | 50 | 56 | 24 | 3 | 2 | 5 | 14 | **21** |

### 2.3 Topic drill files (`study/drills/unit-N/…`)

Paths are relative to `study/drills/`. Question text in these files is in the
scope of #103.

| File | Words | Longest | Longest is | ≥6 all | Cmd | Term | Title | Code | Hdr | LO | Prose | Outside |
|---|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `README.md` | 617 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.1/answers.md` | 339 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.1/items/q01.yaml` | 299 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.1/items/q02.yaml` | 349 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.1/items/q03.yaml` | 397 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.1/worksheet.md` | 294 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.2/answers.md` | 329 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.2/items/q01.yaml` | 322 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.2/items/q02.yaml` | 417 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.2/items/q03.yaml` | 313 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.2/worksheet.md` | 353 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.3/answers.md` | 309 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.3/items/q01.yaml` | 224 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.3/items/q02.yaml` | 417 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.3/items/q03.yaml` | 329 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.3/worksheet.md` | 266 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.4/answers.md` | 324 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.4/items/q01.yaml` | 302 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.4/items/q02.yaml` | 327 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.4/items/q03.yaml` | 336 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.4/worksheet.md` | 283 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.5/answers.md` | 314 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.5/items/q01.yaml` | 238 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.5/items/q02.yaml` | 364 | 8 | Code | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.5/items/q03.yaml` | 439 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1/topic-1.5/worksheet.md` | 313 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.1/answers.md` | 441 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.1/items/q01.yaml` | 284 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.1/items/q02.yaml` | 322 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.1/items/q03.yaml` | 357 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.1/items/q04.yaml` | 390 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.1/worksheet.md` | 349 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.2/answers.md` | 302 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.2/items/q01.yaml` | 254 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.2/items/q02.yaml` | 299 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.2/items/q03.yaml` | 380 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.2/worksheet.md` | 267 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.3/answers.md` | 345 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.3/items/q01.yaml` | 312 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.3/items/q02.yaml` | 362 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.3/items/q03.yaml` | 406 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.3/worksheet.md` | 333 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.4/answers.md` | 314 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.4/items/q01.yaml` | 300 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.4/items/q02.yaml` | 300 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.4/items/q03.yaml` | 410 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-2/topic-2.4/worksheet.md` | 309 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.1/answers.md` | 298 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.1/items/q01.yaml` | 256 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.1/items/q02.yaml` | 291 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.1/items/q03.yaml` | 388 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.1/worksheet.md` | 253 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.2/answers.md` | 306 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.2/items/q01.yaml` | 265 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.2/items/q02.yaml` | 312 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.2/items/q03.yaml` | 362 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.2/worksheet.md` | 251 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.3/answers.md` | 361 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.3/items/q01.yaml` | 305 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.3/items/q02.yaml` | 307 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.3/items/q03.yaml` | 423 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.3/worksheet.md` | 291 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.4/answers.md` | 421 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.4/items/q01.yaml` | 246 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.4/items/q02.yaml` | 390 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.4/items/q03.yaml` | 295 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.4/items/q04.yaml` | 421 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.4/worksheet.md` | 409 | 8 | Hdr | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | **1** |
| `unit-3/topic-3.5/answers.md` | 507 | 6 | Term | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.5/items/q01.yaml` | 349 | 6 | Term | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.5/items/q02.yaml` | 579 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.5/items/q03.yaml` | 391 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.5/items/q04.yaml` | 426 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-3/topic-3.5/worksheet.md` | 694 | 6 | Term | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.1/answers.md` | 396 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.1/items/q01.yaml` | 239 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.1/items/q02.yaml` | 276 | 8 | Code | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.1/items/q03.yaml` | 346 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.1/items/q04.yaml` | 368 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.1/worksheet.md` | 311 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.2/answers.md` | 444 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.2/items/q01.yaml` | 319 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.2/items/q02.yaml` | 314 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.2/items/q03.yaml` | 376 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.2/items/q04.yaml` | 351 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.2/worksheet.md` | 379 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.3/answers.md` | 415 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.3/items/q01.yaml` | 254 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.3/items/q02.yaml` | 325 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.3/items/q03.yaml` | 337 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.3/items/q04.yaml` | 395 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.3/worksheet.md` | 380 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.4/answers.md` | 464 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.4/items/q01.yaml` | 285 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.4/items/q02.yaml` | 376 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.4/items/q03.yaml` | 398 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.4/items/q04.yaml` | 520 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-4/topic-4.4/worksheet.md` | 563 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.1/answers.md` | 421 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.1/items/q01.yaml` | 296 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.1/items/q02.yaml` | 315 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.1/items/q03.yaml` | 324 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.1/items/q04.yaml` | 379 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.1/worksheet.md` | 364 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.2/answers.md` | 400 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.2/items/q01.yaml` | 234 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.2/items/q02.yaml` | 332 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.2/items/q03.yaml` | 301 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.2/items/q04.yaml` | 418 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.2/worksheet.md` | 342 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.3/answers.md` | 425 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.3/items/q01.yaml` | 270 | 8 | Code | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.3/items/q02.yaml` | 306 | 7 | Cmd | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.3/items/q03.yaml` | 270 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.3/items/q04.yaml` | 399 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.3/worksheet.md` | 317 | 7 | Cmd | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.4/answers.md` | 453 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.4/items/q01.yaml` | 277 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.4/items/q02.yaml` | 282 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.4/items/q03.yaml` | 356 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.4/items/q04.yaml` | 339 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.4/worksheet.md` | 292 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.5/answers.md` | 400 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.5/items/q01.yaml` | 272 | 8 | Code | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.5/items/q02.yaml` | 302 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.5/items/q03.yaml` | 321 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.5/items/q04.yaml` | 370 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.5/worksheet.md` | 333 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.6/answers.md` | 475 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.6/items/q01.yaml` | 333 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.6/items/q02.yaml` | 343 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.6/items/q03.yaml` | 397 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.6/items/q04.yaml` | 389 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-5/topic-5.6/worksheet.md` | 427 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| **Total (134 files)** | 46952 | | | 15 | 2 | 8 | 0 | 4 | 1 | 0 | 0 | **1** |

### 2.4 Generated drill files (`study/drills/generated/…`)

Paths are relative to `study/drills/generated/`. Every run here is a firewall
rule table header row, sometimes followed by the first rule (finding S-16).

| File | Words | Longest | Longest is | ≥6 all | Cmd | Term | Title | Code | Hdr | LO | Prose | Outside |
|---|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `chmod/seed-01-12-answers.md` | 89 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-01-12.md` | 337 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-02-12-answers.md` | 100 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-02-12.md` | 326 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-03-12-answers.md` | 100 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-03-12.md` | 336 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-04-12-answers.md` | 101 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-04-12.md` | 319 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-05-12-answers.md` | 100 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-05-12.md` | 332 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-06-12-answers.md` | 95 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-06-12.md` | 331 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-07-12-answers.md` | 97 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-07-12.md` | 339 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-08-12-answers.md` | 101 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-08-12.md` | 344 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-09-12-answers.md` | 96 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-09-12.md` | 336 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-10-12-answers.md` | 100 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod/seed-10-12.md` | 332 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-01-12-answers.md` | 61 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-01-12.md` | 320 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-02-12-answers.md` | 77 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-02-12.md` | 307 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-03-12-answers.md` | 68 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-03-12.md` | 315 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-04-12-answers.md` | 76 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-04-12.md` | 317 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-06-12-answers.md` | 77 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-06-12.md` | 313 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-10-12-answers.md` | 77 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-10-12.md` | 315 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-13-12-answers.md` | 74 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-13-12.md` | 309 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-14-12-answers.md` | 72 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-14-12.md` | 314 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-26-12-answers.md` | 63 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-26-12.md` | 309 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-53-12-answers.md` | 66 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access/seed-53-12.md` | 307 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-01-12-answers.md` | 183 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-01-12.md` | 184 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-02-12-answers.md` | 181 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-02-12.md` | 183 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-04-12-answers.md` | 185 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-04-12.md` | 185 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-05-12-answers.md` | 183 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-05-12.md` | 184 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-11-12-answers.md` | 187 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-11-12.md` | 186 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-15-12-answers.md` | 189 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-15-12.md` | 187 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-25-12-answers.md` | 189 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-25-12.md` | 187 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-32-12-answers.md` | 181 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-32-12.md` | 183 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-55-12-answers.md` | 183 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-55-12.md` | 184 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-69-12-answers.md` | 183 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange/seed-69-12.md` | 184 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-01-12-answers.md` | 99 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-01-12.md` | 165 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-02-12-answers.md` | 109 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-02-12.md` | 162 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-03-12-answers.md` | 105 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-03-12.md` | 159 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-04-12-answers.md` | 108 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-04-12.md` | 165 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-05-12-answers.md` | 101 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-05-12.md` | 168 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-06-12-answers.md` | 104 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-06-12.md` | 165 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-07-12-answers.md` | 105 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-07-12.md` | 165 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-08-12-answers.md` | 106 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-08-12.md` | 159 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-09-12-answers.md` | 104 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-09-12.md` | 165 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-17-12-answers.md` | 100 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace/seed-17-12.md` | 147 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-01-12-answers.md` | 288 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-01-12.md` | 3445 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-02-12-answers.md` | 289 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-02-12.md` | 3499 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-03-12-answers.md` | 288 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-03-12.md` | 3589 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-04-12-answers.md` | 285 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-04-12.md` | 3427 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-05-12-answers.md` | 287 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-05-12.md` | 3391 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-06-12-answers.md` | 286 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-06-12.md` | 3553 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-07-12-answers.md` | 286 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-07-12.md` | 3409 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-08-12-answers.md` | 285 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-08-12.md` | 3517 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-09-12-answers.md` | 289 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-09-12.md` | 3463 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-10-12-answers.md` | 286 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window/seed-10-12.md` | 3553 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-01-12-answers.md` | 104 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-01-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-04-12-answers.md` | 106 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-04-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-06-12-answers.md` | 103 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-06-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-07-12-answers.md` | 114 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-07-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-10-12-answers.md` | 108 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-10-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-11-12-answers.md` | 103 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-11-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-158-12-answers.md` | 115 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-158-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-18-12-answers.md` | 112 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-18-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-45-12-answers.md` | 116 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-45-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-88-12-answers.md` | 109 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string/seed-88-12.md` | 55 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-01-12-answers.md` | 126 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-01-12.md` | 859 | 7 | Hdr | 3 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | **3** |
| `packet-trace/seed-02-12-answers.md` | 128 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-02-12.md` | 906 | 8 | Hdr | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | **4** |
| `packet-trace/seed-03-12-answers.md` | 124 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-03-12.md` | 838 | 7 | Hdr | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | **4** |
| `packet-trace/seed-04-12-answers.md` | 123 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-04-12.md` | 849 | 8 | Hdr | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | **4** |
| `packet-trace/seed-05-12-answers.md` | 122 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-05-12.md` | 853 | 6 | Hdr | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | **1** |
| `packet-trace/seed-06-12-answers.md` | 122 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-06-12.md` | 838 | 7 | Hdr | 3 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | **3** |
| `packet-trace/seed-07-12-answers.md` | 124 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-07-12.md` | 873 | 6 | Hdr | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | **1** |
| `packet-trace/seed-08-12-answers.md` | 127 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-08-12.md` | 901 | 8 | Hdr | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | **1** |
| `packet-trace/seed-09-12-answers.md` | 125 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-09-12.md` | 871 | 9 | Hdr | 5 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | **5** |
| `packet-trace/seed-10-12-answers.md` | 127 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace/seed-10-12.md` | 863 | 8 | Hdr | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | **1** |
| `request-class/seed-01-12-answers.md` | 137 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-01-12.md` | 377 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-02-12-answers.md` | 138 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-02-12.md` | 378 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-03-12-answers.md` | 128 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-03-12.md` | 387 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-04-12-answers.md` | 133 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-04-12.md` | 375 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-05-12-answers.md` | 136 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-05-12.md` | 379 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-06-12-answers.md` | 126 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-06-12.md` | 380 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-07-12-answers.md` | 130 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-07-12.md` | 380 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-08-12-answers.md` | 120 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-08-12.md` | 381 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-09-12-answers.md` | 130 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-09-12.md` | 378 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-12-12-answers.md` | 135 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class/seed-12-12.md` | 375 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-01-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-01-12.md` | 977 | 6 | Hdr | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | **2** |
| `rule-swap/seed-02-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-02-12.md` | 1004 | 7 | Hdr | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | **2** |
| `rule-swap/seed-03-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-03-12.md` | 1029 | 8 | Hdr | 6 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | **6** |
| `rule-swap/seed-04-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-04-12.md` | 1093 | 8 | Hdr | 5 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | **5** |
| `rule-swap/seed-05-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-05-12.md` | 1036 | 9 | Hdr | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | **4** |
| `rule-swap/seed-06-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-06-12.md` | 1014 | 7 | Hdr | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | **2** |
| `rule-swap/seed-07-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-07-12.md` | 1066 | 6 | Hdr | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | **1** |
| `rule-swap/seed-08-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-08-12.md` | 1011 | 7 | Hdr | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | **4** |
| `rule-swap/seed-09-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-09-12.md` | 1024 | 6 | Hdr | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | **2** |
| `rule-swap/seed-10-12-answers.md` | 191 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap/seed-10-12.md` | 1021 | 7 | Hdr | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | **4** |
| `string-to-numeric/seed-01-12-answers.md` | 98 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-01-12.md` | 197 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-03-12-answers.md` | 92 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-03-12.md` | 195 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-04-12-answers.md` | 88 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-04-12.md` | 194 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-05-12-answers.md` | 89 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-05-12.md` | 196 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-109-12-answers.md` | 95 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-109-12.md` | 200 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-27-12-answers.md` | 90 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-27-12.md` | 195 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-39-12-answers.md` | 91 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-39-12.md` | 198 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-55-12-answers.md` | 89 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-55-12.md` | 200 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-67-12-answers.md` | 94 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-67-12.md` | 196 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-84-12-answers.md` | 91 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric/seed-84-12.md` | 195 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| **Total (200 files)** | 83925 | | | 59 | 0 | 0 | 0 | 0 | 59 | 0 | 0 | **59** |

### 2.5 Built study PDFs (`release/study/…` in the bundle)

Paths are relative to `study/` in the bundle. Text is taken from the PDF, so a
run can be cut or joined by line wrapping.

| File | Words | Longest | Longest is | ≥6 all | Cmd | Term | Title | Code | Hdr | LO | Prose | Outside |
|---|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `checklist.pdf` | 1729 | 7 | LO | 6 | 0 | 0 | 1 | 0 | 0 | 5 | 0 | **5** |
| `crypto-and-hashing.pdf` | 3026 | 13 | Cmd | 24 | 22 | 2 | 0 | 0 | 0 | 0 | 0 | **0** |
| `firewall-tables.pdf` | 1189 | 6 | Cmd | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `glossary.pdf` | 21328 | 10 | Prose | 24 | 0 | 21 | 0 | 0 | 0 | 0 | 3 | **3** |
| `log-indicators.pdf` | 5374 | 8 | Prose | 10 | 6 | 3 | 0 | 0 | 0 | 0 | 1 | **1** |
| `permissions.pdf` | 1127 | 7 | Cmd | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `plan.pdf` | 190 | 7 | Title | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | **0** |
| `topic-1.1.pdf` | 651 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-1.2.pdf` | 699 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-1.3.pdf` | 593 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-1.4.pdf` | 625 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-1.5.pdf` | 645 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-2.1.pdf` | 808 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-2.2.pdf` | 587 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-2.3.pdf` | 696 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-2.4.pdf` | 641 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-3.1.pdf` | 569 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-3.2.pdf` | 575 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-3.3.pdf` | 670 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-3.4.pdf` | 857 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-3.5.pdf` | 1227 | 6 | Term | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-4.1.pdf` | 725 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-4.2.pdf` | 850 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-4.3.pdf` | 822 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-4.4.pdf` | 1057 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-5.1.pdf` | 803 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-5.2.pdf` | 759 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-5.3.pdf` | 759 | 7 | Cmd | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-5.4.pdf` | 762 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-5.5.pdf` | 760 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `topic-5.6.pdf` | 927 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `unit-1.pdf` | 8342 | 7 | Title | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | **0** |
| `unit-2.pdf` | 9783 | 9 | Prose | 3 | 0 | 1 | 1 | 0 | 0 | 0 | 1 | **1** |
| `unit-3.pdf` | 11215 | 9 | Title | 14 | 3 | 6 | 2 | 0 | 0 | 0 | 3 | **3** |
| `unit-4.pdf` | 8214 | 6 | Title | 7 | 0 | 4 | 2 | 0 | 0 | 0 | 1 | **1** |
| `unit-5.pdf` | 11347 | 12 | Cmd | 23 | 9 | 8 | 5 | 0 | 0 | 0 | 1 | **1** |
| **Total (36 files)** | 100931 | | | 125 | 44 | 49 | 17 | 0 | 0 | 5 | 10 | **15** |

Generated drill PDFs. Their rule tables extract cell by cell, so the header
rows measured in section 2.4 do not form runs here.

| File | Words | Longest | Longest is | ≥6 all | Cmd | Term | Title | Code | Hdr | LO | Prose | Outside |
|---|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `chmod-seed-01-12.pdf` | 440 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-02-12.pdf` | 440 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-03-12.pdf` | 450 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-04-12.pdf` | 434 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-05-12.pdf` | 446 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-06-12.pdf` | 440 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-07-12.pdf` | 450 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-08-12.pdf` | 459 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-09-12.pdf` | 446 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `chmod-seed-10-12.pdf` | 446 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-01-12.pdf` | 399 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-02-12.pdf` | 397 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-03-12.pdf` | 398 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-04-12.pdf` | 410 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-06-12.pdf` | 408 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-10-12.pdf` | 407 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-13-12.pdf` | 400 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-14-12.pdf` | 400 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-26-12.pdf` | 389 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `file-access-seed-53-12.pdf` | 387 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-01-12.pdf` | 385 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-02-12.pdf` | 382 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-04-12.pdf` | 388 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-05-12.pdf` | 385 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-11-12.pdf` | 391 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-15-12.pdf` | 394 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-25-12.pdf` | 394 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-32-12.pdf` | 382 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-55-12.pdf` | 385 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `key-exchange-seed-69-12.pdf` | 385 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-01-12.pdf` | 290 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-02-12.pdf` | 297 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-03-12.pdf` | 290 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-04-12.pdf` | 299 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-05-12.pdf` | 295 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-06-12.pdf` | 295 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-07-12.pdf` | 296 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-08-12.pdf` | 291 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-09-12.pdf` | 295 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `keyspace-seed-17-12.pdf` | 273 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-01-12.pdf` | 3811 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-02-12.pdf` | 3866 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-03-12.pdf` | 3955 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-04-12.pdf` | 3790 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-05-12.pdf` | 3756 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-06-12.pdf` | 3917 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-07-12.pdf` | 3773 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-08-12.pdf` | 3880 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-09-12.pdf` | 3830 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `login-window-seed-10-12.pdf` | 3917 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-01-12.pdf` | 193 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-04-12.pdf` | 195 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-06-12.pdf` | 192 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-07-12.pdf` | 203 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-10-12.pdf` | 197 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-11-12.pdf` | 192 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-158-12.pdf` | 204 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-18-12.pdf` | 201 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-45-12.pdf` | 205 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `numeric-to-string-seed-88-12.pdf` | 198 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-01-12.pdf` | 1045 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-02-12.pdf` | 1094 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-03-12.pdf` | 1022 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-04-12.pdf` | 1032 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-05-12.pdf` | 1035 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-06-12.pdf` | 1020 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-07-12.pdf` | 1057 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-08-12.pdf` | 1088 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-09-12.pdf` | 1056 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `packet-trace-seed-10-12.pdf` | 1050 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-01-12.pdf` | 535 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-02-12.pdf` | 535 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-03-12.pdf` | 537 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-04-12.pdf` | 530 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-05-12.pdf` | 536 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-06-12.pdf` | 525 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-07-12.pdf` | 530 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-08-12.pdf` | 519 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-09-12.pdf` | 528 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `request-class-seed-12-12.pdf` | 533 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-01-12.pdf` | 1243 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-02-12.pdf` | 1270 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-03-12.pdf` | 1295 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-04-12.pdf` | 1359 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-05-12.pdf` | 1302 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-06-12.pdf` | 1280 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-07-12.pdf` | 1332 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-08-12.pdf` | 1277 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-09-12.pdf` | 1290 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `rule-swap-seed-10-12.pdf` | 1287 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-01-12.pdf` | 329 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-03-12.pdf` | 321 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-04-12.pdf` | 316 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-05-12.pdf` | 319 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-109-12.pdf` | 329 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-27-12.pdf` | 319 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-39-12.pdf` | 323 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-55-12.pdf` | 323 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-67-12.pdf` | 324 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `string-to-numeric-seed-84-12.pdf` | 320 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| **Total (100 files)** | 87678 | | | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |

### 2.6 App bundle

Only the exam data files hold runs of six or more; their content is exam
material (#103). `app.js`, `index.html`, the catalogue and the licence texts
have none.

| File | Words | Longest | Longest is | ≥6 all | Cmd | Term | Title | Code | Hdr | LO | Prose | Outside |
|---|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `THIRD-PARTY-LICENSES.txt` | 5800 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `app.js` | 127483 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/catalog.js` | 146 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-1.answers.js` | 12569 | 12 | Code | 4 | 0 | 0 | 0 | 3 | 0 | 0 | 1 | **1** |
| `exams/exam-1.questions.js` | 11608 | 7 | Term | 5 | 4 | 1 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-1/figures/q19-zones.svg` | 20 | 1 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-1/figures/q23.svg` | 40 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-1/figures/q47-groups.svg` | 29 | 1 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-1/figures/q49.svg` | 19 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-2.answers.js` | 12972 | 8 | Code | 3 | 0 | 0 | 0 | 2 | 0 | 0 | 1 | **1** |
| `exams/exam-2.questions.js` | 11877 | 6 | Term | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-2/figures/q15.svg` | 22 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-2/figures/q27-coverage.svg` | 19 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-2/figures/q37.svg` | 78 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-2/figures/q51-vpn-routes.svg` | 51 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-3.answers.js` | 12559 | 12 | Code | 6 | 0 | 2 | 0 | 4 | 0 | 0 | 0 | **0** |
| `exams/exam-3.questions.js` | 11958 | 7 | Cmd | 4 | 2 | 1 | 0 | 0 | 0 | 0 | 1 | **1** |
| `exams/exam-3/figures/q13-celgrove-segments.svg` | 161 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-3/figures/q31-paths.svg` | 24 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-3/figures/q55.svg` | 29 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-3/figures/q58-segments.svg` | 18 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-4.answers.js` | 12802 | 8 | Code | 4 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | **2** |
| `exams/exam-4.questions.js` | 12098 | 8 | Prose | 5 | 3 | 0 | 0 | 0 | 0 | 0 | 2 | **2** |
| `exams/exam-4/figures/q31.svg` | 13 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-4/figures/q48-field-devices.svg` | 75 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-4/figures/q50.svg` | 23 | 1 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-4/figures/q58-gateway.svg` | 35 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-5.answers.js` | 13437 | 8 | Code | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | **0** |
| `exams/exam-5.questions.js` | 11937 | 7 | Cmd | 10 | 8 | 2 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-5/figures/q03-subnets.svg` | 38 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-5/figures/q09-layouts.svg` | 31 | 1 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-5/figures/q12-routes.svg` | 38 | 1 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exams/exam-5/figures/q16.svg` | 105 | 2 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `fonts/noto-sans-math/OFL.txt` | 686 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `fonts/noto-serif/OFL.txt` | 710 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `fonts/roboto-mono/OFL.txt` | 707 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `fonts/roboto/OFL.txt` | 708 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `index.html` | 2 | 1 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| **Total (38 files)** | 260927 | | | 44 | 18 | 7 | 0 | 12 | 0 | 0 | 7 | **7** |

### 2.7 Every distinct run of six or more words outside exam material

One row per distinct run, after dropping a run that lies inside a longer run at
the same places. *In*: S source file, P study PDF, A app bundle. Fragments are
shown normalized and cut to 12 words; each is our text at the location given.
Row 3 is the PDF's line-wrapped copy of row 1.

| # | Class | Words | Shared fragment (normalized; at most 12 words shown) | In | Our location | Reference |
|--:|---|--:|---|---|---|---|
| 1 | prose | 10 | less to install and maintain than the expected loss from | SP | `study/glossary.md:180`; `study/guides/unit-2.md:153`; `study/glossary.pdf p8` | p59 |
| 2 | prose | 9 | set of rules called an access control list acl | SP | `study/guides/unit-3.md:337`; `study/unit-3.pdf p12` | p85 |
| 3 | prose | 9 | to install and maintain than the expected loss from | P | `study/unit-2.pdf p6` | p59 |
| 4 | prose | 8 | between the internal network and the public internet | SP | `study/guides/unit-3.md:325`; `study/unit-3.pdf p11` | p86 |
| 5 | prose | 8 | icmp requests sent to the networks broadcast address | SP | `study/reference/log-indicators.md:356`; `study/log-indicators.pdf p4` | p92 |
| 6 | prose | 7 | recognition dedication to a cause revenge politics | S | `specs/framework/unit-1.yaml:153` | p44 |
| 7 | prose | 6 | after 3 5 invalid login attempts | SP | `study/glossary.md:19`; `study/glossary.md:41`; `study/guides/unit-4.md:219` +3 more | p110 |
| 8 | prose | 6 | at least one character from each | S | `specs/framework/unit-4.yaml:397` | p110 |
| 9 | prose | 6 | key is derived from the password | S | `specs/framework/unit-5.yaml:848` | p140 |
| 10 | prose | 6 | networks devices and applications for known | SP | `study/guides/unit-3.md:87`; `study/unit-3.pdf p3` | p78 |
| 11 | prose | 6 | recommendations for both symmetric and asymmetric | SP | `specs/framework/unit-5.yaml:543`; `study/guides/unit-5.md:762`; `study/unit-5.pdf p13` | p143 |
| 12 | lo-wording | 7 | 3 5 b explain how organizations can | SP | `study/checklist.md:61`; `study/checklist.pdf p2` | p75, p90 |
| 13 | lo-wording | 6 | 1 5 b explain how ai | SP | `study/checklist.md:27`; `study/checklist.pdf p1` | p30, p39, p48, p49 |
| 14 | lo-wording | 6 | 3 4 b explain how a | SP | `study/checklist.md:57`; `study/checklist.pdf p2` | p75, p85, p86 |
| 15 | lo-wording | 6 | 3 5 e apply detection techniques | SP | `study/checklist.md:64`; `study/checklist.pdf p2` | p75, p92, p93 |
| 16 | lo-wording | 6 | 5 3 a explain how encryption | SP | `study/checklist.md:94`; `study/checklist.pdf p3` | p126, p139, p140 |
| 17 | named-term | 9 | the health insurance portability and accountability act of 1996 | SP | `specs/framework/unit-5.yaml:209`; `study/glossary.md:358`; `study/guides/unit-5.md:247` +4 more | p132 |
| 18 | named-term | 9 | the payment card industry data security standard pci dss | SP | `specs/framework/unit-5.yaml:209`; `study/glossary.md:584`; `study/guides/unit-5.md:249` +4 more | p18, p132 |
| 19 | named-term | 8 | 4 4 a 2 an indicator of compromise | SP | `study/reference/log-indicators.md:183`; `study/log-indicators.pdf p2` | p117 |
| 20 | named-term | 8 | health insurance portability and accountability act of 1996 | SP | `specs/framework/unit-5.yaml:210`; `study/glossary.md:358`; `study/glossary.pdf p15` | p132 |
| 21 | named-term | 8 | payment card industry data security standard pci dss | SP | `specs/framework/unit-5.yaml:210`; `study/glossary.md:583`; `study/glossary.md:584` +2 more | p18, p132 |
| 22 | named-term | 8 | the childrens online privacy protection act of 1998 | SP | `specs/framework/unit-5.yaml:209`; `study/glossary.md:148`; `study/guides/unit-5.md:242` +4 more | p132 |
| 23 | named-term | 7 | an endpoint detection and response edr service | S | `specs/framework/unit-2.yaml:290` | p118 |
| 24 | named-term | 7 | childrens online privacy protection act of 1998 | SP | `specs/framework/unit-5.yaml:210`; `study/glossary.md:148`; `study/glossary.pdf p7` | p132 |
| 25 | named-term | 7 | md5 sha 1 sha 256 sha 512 | SP | `specs/framework/unit-4.yaml:214`; `specs/framework/unit-4.yaml:216`; `study/reference/crypto-and-hashing.md:216` +1 more | p106 |
| 26 | named-term | 6 | a network intrusion detection system nids | SP | `study/glossary.md:518`; `study/guides/unit-3.md:459`; `study/glossary.pdf p23` +1 more | p89 |
| 27 | named-term | 6 | a network intrusion prevention system nips | SP | `study/drills/unit-3/topic-3.5/answers.md:5`; `study/drills/unit-3/topic-3.5/answers.md:7`; `study/drills/unit-3/topic-3.5/items/q01.yaml:51` +6 more | p89 |
| 28 | named-term | 6 | a security information and event management | SP | `study/drills/unit-3/topic-3.5/items/q01.yaml:43`; `study/drills/unit-3/topic-3.5/worksheet.md:24`; `study/topic-3.5.pdf p1` | p89 |
| 29 | named-term | 6 | an indicator of compromise ioc is | SP | `study/glossary.md:391`; `study/guides/unit-3.md:522`; `study/guides/unit-4.md:357` +5 more | p117 |
| 30 | named-term | 6 | defense in depth defense in depth | SP | `study/glossary.md:217`; `study/glossary.pdf p10` | p62 |
| 31 | named-term | 6 | endpoint detection and response edr service | SP | `study/guides/unit-4.md:394`; `study/reference/log-indicators.md:397`; `study/log-indicators.pdf p4` +1 more | p118 |
| 32 | named-term | 6 | rsa and elliptic curve cryptography ecc | SP | `study/guides/unit-5.md:775`; `study/reference/crypto-and-hashing.md:25`; `study/crypto-and-hashing.pdf p1` +1 more | p143 |
| 33 | named-term | 6 | rule based access control rubac checks | SP | `study/glossary.md:709`; `study/guides/unit-5.md:451`; `study/glossary.pdf p31` +1 more | p133 |
| 34 | named-term | 6 | security information and event management siem | SP | `specs/framework/unit-3.yaml:400`; `study/glossary.md:730`; `study/glossary.md:731` +10 more | p89 |
| 35 | named-term | 6 | security information and event management system | SP | `study/drills/unit-3/topic-3.5/items/q01.yaml:43`; `study/drills/unit-3/topic-3.5/worksheet.md:24`; `study/topic-3.5.pdf p1` | p31, p165 |
| 36 | named-term | 6 | signature based and anomaly based detection | S | `specs/framework/unit-4.yaml:770` | p91 |
| 37 | named-term | 6 | split tunneling also called dual tunneling | SP | `study/glossary.md:266`; `study/glossary.md:774`; `study/guides/unit-3.md:156` +3 more | p81 |
| 38 | named-term | 6 | the basic input output system bios | SP | `study/glossary.md:113`; `study/guides/unit-4.md:77`; `study/glossary.pdf p5` +1 more | p104 |
| 39 | table-header | 9 | direction protocol port source 1 allow inbound tcp 22 | S | `study/drills/generated/packet-trace/seed-09-12.md:96`; `study/drills/generated/rule-swap/seed-05-12.md:69` | p158 |
| 40 | table-header | 8 | direction protocol port source 1 allow inbound tcp | S | `study/drills/generated/packet-trace/seed-02-12.md:110`; `study/drills/generated/packet-trace/seed-04-12.md:108`; `study/drills/generated/packet-trace/seed-04-12.md:72` +12 more | p158 |
| 41 | table-header | 7 | direction protocol port source 1 allow inbound | S | `study/drills/generated/packet-trace/seed-01-12.md:34`; `study/drills/generated/packet-trace/seed-03-12.md:36`; `study/drills/generated/packet-trace/seed-03-12.md:60` +13 more | p158 |
| 42 | table-header | 6 | direction protocol port source 1 allow | S | `study/drills/generated/packet-trace/seed-01-12.md:23`; `study/drills/generated/packet-trace/seed-01-12.md:72`; `study/drills/generated/packet-trace/seed-02-12.md:123` +26 more | p158 |
| 43 | title | 11 | 5 2 protecting applications and data managerial controls and access controls | SP | `study/guides/unit-5.md:209`; `study/unit-5.pdf p4` | p26, p126, p131 |
| 44 | title | 9 | 3 2 protecting networks managerial controls and wireless security | SP | `study/guides/unit-3.md:130`; `study/unit-3.pdf p5` | p26, p75, p80 |
| 45 | title | 9 | protecting applications and data managerial controls and access controls | S | `specs/framework/unit-5.yaml:171` | p26, p126, p131 |
| 46 | title | 8 | 5 1 application and data vulnerabilities and attacks | SP | `study/guides/unit-5.md:22`; `study/unit-5.pdf p1` | p26, p126, p127 |
| 47 | title | 8 | 5 6 detecting attacks on data and applications | SP | `study/guides/unit-5.md:1051`; `study/unit-5.pdf p18` | p26, p126, p148 |
| 48 | title | 7 | 1 3 best practices for public networks | SP | `study/guides/unit-1.md:335`; `study/unit-1.pdf p6` | p25, p30, p39, p44 |
| 49 | title | 7 | 1 5 leveraging ai in cyber defense | SP | `study/guides/unit-1.md:690`; `study/unit-1.pdf p12` | p25, p30, p39, p48 |
| 50 | title | 7 | 5 3 protecting stored data with cryptography | SP | `study/guides/unit-5.md:501`; `study/unit-5.pdf p9` | p26, p126, p139 |
| 51 | title | 7 | protecting networks managerial controls and wireless security | S | `specs/framework/unit-3.yaml:137` | p26, p75, p80 |
| 52 | title | 7 | unit 5 securing applications and data 30 | SP | `study/plan.md:11`; `study/plan.pdf p1` | p122, p124 |
| 53 | title | 6 | 1 4 ai based cybersecurity attacks | SP | `study/guides/unit-1.md:512`; `study/unit-1.pdf p9` | p25, p30, p39, p46 |
| 54 | title | 6 | 1 analyze risk 2 mitigate risk | S | `specs/exam-format.md:15` | p42, p44, p46, p55 |
| 55 | title | 6 | 2 2 physical vulnerabilities and attacks | SP | `study/guides/unit-2.md:243`; `study/unit-2.pdf p8` | p25, p54, p63 |
| 56 | title | 6 | 3 1 network vulnerabilities and attacks | SP | `study/guides/unit-3.md:23`; `study/unit-3.pdf p1` | p26, p75, p76 |
| 57 | title | 6 | 4 1 device vulnerabilities and attacks | SP | `study/guides/unit-4.md:13`; `study/unit-4.pdf p1` | p26, p101, p102 |
| 58 | title | 6 | 4 4 detecting attacks on devices | SP | `study/guides/unit-4.md:347`; `study/unit-4.pdf p12` | p26, p101, p117 |
| 59 | title | 6 | application and data vulnerabilities and attacks | S | `specs/framework/unit-5.yaml:9` | p26, p126, p127 |
| 60 | title | 6 | detecting attacks on data and applications | S | `specs/framework/unit-5.yaml:657` | p26, p126, p148 |
| 61 | title | 6 | unit 1 introduction to security 10 | SP | `study/plan.md:9`; `study/plan.pdf p1` | p32 |
| 62 | title | 6 | unit 1 introduction to security unit | S | `study/README.md:12` | p30, p35, p39 |
| 63 | title | 6 | unit 5 securing applications and data | SP | `study/README.md:16`; `study/checklist.md:85`; `study/guides/unit-5.md:7` +4 more | p122, p124, p125, p126 +13 |
| 64 | command | 13 | openssl enc aes 128 cbc d in test enc k password out … | SP | `specs/framework/unit-5.yaml:466`; `study/reference/crypto-and-hashing.md:78`; `study/crypto-and-hashing.pdf p1` | p140 |
| 65 | command | 13 | openssl enc aes 128 cbc e in test k password out test … | SP | `specs/framework/unit-5.yaml:465`; `study/reference/crypto-and-hashing.md:77`; `study/crypto-and-hashing.pdf p1` | p140 |
| 66 | command | 12 | openssl enc aes 128 cbc e in test k password out test | SP | `study/guides/unit-5.md:588`; `study/unit-5.pdf p10` | p140 |
| 67 | command | 12 | openssl pkeyutl encrypt pubin inkey public pem in test out test enc | SP | `specs/framework/unit-5.yaml:593`; `study/reference/crypto-and-hashing.md:120`; `study/reference/crypto-and-hashing.md:152` +1 more | p144 |
| 68 | command | 11 | deny inbound tcp port 80 from 192 168 1 0 24 | S | `specs/framework/unit-3.yaml:355` | p86 |
| 69 | command | 11 | openssl pkeyutl decrypt inkey rsa pem in test enc out test | SP | `specs/framework/unit-5.yaml:594`; `study/reference/crypto-and-hashing.md:121`; `study/crypto-and-hashing.pdf p2` | p144 |
| 70 | command | 11 | openssl pkeyutl encrypt pubin inkey public pem in test out test | SP | `study/guides/unit-5.md:795`; `study/unit-5.pdf p14` | p144 |
| 71 | command | 11 | openssl rsa pubout in rsa pem outform pem out public pem | SP | `specs/framework/unit-5.yaml:592`; `study/guides/unit-5.md:794`; `study/reference/crypto-and-hashing.md:119` +2 more | p144 |
| 72 | command | 10 | openssl pkeyutl decrypt inkey rsa pem in test enc out | SP | `study/reference/crypto-and-hashing.md:153`; `study/crypto-and-hashing.pdf p2` | p144 |
| 73 | command | 9 | openssl enc aes 128 cbc d in test enc | SP | `study/reference/crypto-and-hashing.md:101`; `study/crypto-and-hashing.pdf p2` | p140 |
| 74 | command | 8 | openssl enc aes 128 cbc d in test | SP | `study/guides/unit-5.md:589`; `study/unit-5.pdf p10` | p140 |
| 75 | command | 8 | openssl enc aes 128 cbc e in test | SP | `study/reference/crypto-and-hashing.md:100`; `study/crypto-and-hashing.pdf p2` | p140 |
| 76 | command | 8 | openssl pkeyutl decrypt inkey rsa pem in test | SP | `study/guides/unit-5.md:796`; `study/unit-5.pdf p14` | p144 |
| 77 | command | 7 | allow inbound tcp port 22 from all | S | `specs/framework/unit-3.yaml:354`; `specs/framework/unit-3.yaml:363` | p86, p87 |
| 78 | command | 7 | kernel ufw block in eth0 out src | SP | `study/reference/log-indicators.md:324`; `study/reference/log-indicators.md:325`; `study/reference/log-indicators.md:326` +4 more | p168, p169 |
| 79 | command | 7 | openssl enc aes 128 cbc e in | SP | `study/drills/unit-5/topic-5.3/items/q02.yaml:17`; `study/drills/unit-5/topic-5.3/worksheet.md:20`; `study/topic-5.3.pdf p1` | p140 |
| 80 | command | 7 | owner g group o others a all | SP | `study/reference/crypto-and-hashing.md:299`; `study/reference/permissions.md:75`; `study/crypto-and-hashing.pdf p4` +1 more | p136 |
| 81 | command | 6 | allow inbound tcp port 22 from | SP | `study/guides/unit-3.md:375`; `study/guides/unit-3.md:433`; `study/reference/firewall-tables.md:33` +3 more | p86, p87 |
| 82 | command | 6 | deny inbound tcp all from all | SP | `specs/framework/unit-3.yaml:364`; `study/reference/firewall-tables.md:38`; `study/firewall-tables.pdf p1` | p87 |
| 83 | command | 6 | deny inbound tcp port 80 from | SP | `study/guides/unit-3.md:374`; `study/unit-3.pdf p13` | p86 |
| 84 | command | 6 | openssl enc aes 128 cbc d | SP | `study/guides/unit-5.md:607`; `study/guides/unit-5.md:684`; `study/unit-5.pdf p11` +1 more | p140 |
| 85 | command | 6 | openssl enc aes 128 cbc e | SP | `study/guides/unit-5.md:606`; `study/reference/crypto-and-hashing.md:149`; `study/reference/crypto-and-hashing.md:182` +6 more | p140 |
| 86 | command | 6 | openssl genrsa out rsa pem 2048 | SP | `specs/framework/unit-5.yaml:591`; `study/guides/unit-5.md:793`; `study/reference/crypto-and-hashing.md:118` +3 more | p144 |
| 87 | command | 6 | openssl rsa pubout in rsa pem | SP | `study/reference/crypto-and-hashing.md:151`; `study/crypto-and-hashing.pdf p2` | p144 |
| 88 | command | 6 | r read w write x execute | S | `specs/framework/unit-5.yaml:367` | p136 |
| 89 | code-list | 45 | 3 1 a 3 4 b 3 4 d 3 5 a … | S | `specs/calibration.yaml:139` | p174 |
| 90 | code-list | 12 | 2 a 2 b 2 c 2 d 3 b 3 d | S | `specs/calibration.yaml:138` | p174 |
| 91 | code-list | 10 | 2 a 2 b 2 c 2 d 3 b | S | `specs/exam-format.md:43` | p174 |
| 92 | code-list | 8 | 1 5 a 1 1 5 a 2 | S | `study/drills/unit-1/topic-1.5/items/q02.yaml:10` | p48 |
| 93 | code-list | 8 | 4 1 a 1 4 1 a 2 | S | `study/drills/unit-4/topic-4.1/items/q02.yaml:9` | p102 |
| 94 | code-list | 8 | 5 3 a 1 5 3 a 2 | S | `study/drills/unit-5/topic-5.3/items/q01.yaml:9` | p139 |
| 95 | code-list | 8 | 5 5 a 1 5 5 a 2 | S | `study/drills/unit-5/topic-5.5/items/q01.yaml:9` | p146 |

### 2.8 Runs seen only in exam material (cross-reference to #103)

Exam PDFs and the app's exam data are outside this audit. These rows are passed
on as facts for #103 and are not findings here. Code lists, commands and table
rows are omitted.

| Class | Words | Shared fragment (at most 12 words shown) | Our location | Reference |
|---|--:|---|---|---|
| prose | 8 | rules are checked in order and the first | `exam-4/section-ii.pdf p5`; `exams/exam-4.questions.js` | p86 |
| prose | 7 | aes encryption with a minimum key length | `exam-4/explanations.pdf p13`; `exams/exam-4.answers.js` | p81 |
| prose | 7 | embedded computers tend to be slower and | `exam-1/explanations.pdf p11`; `exams/exam-1.answers.js` | p102 |
| prose | 6 | analyzes network traffic for signs of | `exam-2/explanations.pdf p3`; `exams/exam-2.answers.js` | p31 |
| prose | 6 | at least one character from each | `exam-3/section-i.pdf p4`; `exams/exam-3.questions.js` | p110 |
| prose | 6 | the likelihood and impact of a | `exam-4/section-i.pdf p3`; `exams/exam-4.questions.js` | p72 |
| prose | 6 | the port in rule 2 to | `exam-4/scoring-guidelines.pdf p7`; `exams/exam-4.answers.js` | p177 |
| named-term | 7 | security information and event management siem system | `exam-1/section-i.pdf p4`; `exams/exam-1.questions.js` | p89 |
| named-term | 6 | a network intrusion detection system nids | `exam-3/explanations.pdf p10`; `exam-5/section-i.pdf p17`; `exams/exam-3.answers.js` +1 more | p89 |
| named-term | 6 | a network intrusion prevention system nips | `exam-2/section-i.pdf p3`; `exam-5/section-i.pdf p17`; `exams/exam-2.questions.js` +1 more | p89 |
| named-term | 6 | rsa and elliptic curve cryptography ecc | `exam-3/section-i.pdf p1`; `exams/exam-3.questions.js` | p143 |

Per-file figures for the exam PDFs:

| File | Words | Longest | Longest is | ≥6 all | Cmd | Term | Title | Code | Hdr | LO | Prose | Outside |
|---|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `all-keys.pdf` | 3245 | 6 | Code | 11 | 0 | 0 | 0 | 11 | 0 | 0 | 0 | **0** |
| `exam-1/answer-key.pdf` | 649 | 6 | Code | 4 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | **0** |
| `exam-1/answer-sheet.pdf` | 339 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-1/explanations.pdf` | 7086 | 7 | Prose | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | **1** |
| `exam-1/score-worksheet.pdf` | 108 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-1/scoring-guidelines.pdf` | 3300 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-1/section-i.pdf` | 7134 | 7 | Term | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-1/section-ii.pdf` | 2622 | 7 | Cmd | 7 | 4 | 0 | 0 | 3 | 0 | 0 | 0 | **0** |
| `exam-2/answer-key.pdf` | 649 | 6 | Code | 3 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | **0** |
| `exam-2/answer-sheet.pdf` | 339 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-2/explanations.pdf` | 7275 | 6 | Prose | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | **1** |
| `exam-2/score-worksheet.pdf` | 108 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-2/scoring-guidelines.pdf` | 3485 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-2/section-i.pdf` | 7267 | 6 | Term | 2 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | **0** |
| `exam-2/section-ii.pdf` | 2742 | 6 | Code | 3 | 1 | 0 | 0 | 2 | 0 | 0 | 0 | **0** |
| `exam-3/answer-key.pdf` | 649 | 6 | Code | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | **0** |
| `exam-3/answer-sheet.pdf` | 339 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-3/explanations.pdf` | 7245 | 6 | Term | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-3/score-worksheet.pdf` | 108 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-3/scoring-guidelines.pdf` | 3124 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-3/section-i.pdf` | 7398 | 6 | Term | 3 | 0 | 1 | 0 | 1 | 0 | 0 | 1 | **1** |
| `exam-3/section-ii.pdf` | 2621 | 7 | Cmd | 4 | 2 | 0 | 0 | 2 | 0 | 0 | 0 | **0** |
| `exam-4/answer-key.pdf` | 649 | 6 | Code | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | **0** |
| `exam-4/answer-sheet.pdf` | 339 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-4/explanations.pdf` | 7001 | 7 | Prose | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | **1** |
| `exam-4/score-worksheet.pdf` | 108 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-4/scoring-guidelines.pdf` | 3566 | 6 | Prose | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | **1** |
| `exam-4/section-i.pdf` | 7583 | 6 | Prose | 5 | 3 | 0 | 0 | 1 | 0 | 0 | 1 | **1** |
| `exam-4/section-ii.pdf` | 2647 | 8 | Prose | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | **1** |
| `exam-5/answer-key.pdf` | 649 | 6 | Code | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | **0** |
| `exam-5/answer-sheet.pdf` | 339 | 4 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-5/explanations.pdf` | 7886 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-5/score-worksheet.pdf` | 108 | 3 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-5/scoring-guidelines.pdf` | 3272 | 5 | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** |
| `exam-5/section-i.pdf` | 7398 | 8 | Hdr | 5 | 1 | 2 | 0 | 1 | 1 | 0 | 0 | **1** |
| `exam-5/section-ii.pdf` | 2718 | 7 | Cmd | 10 | 8 | 0 | 0 | 2 | 0 | 0 | 0 | **0** |
| **Total (36 files)** | 112095 | | | 70 | 19 | 7 | 0 | 36 | 1 | 0 | 7 | **8** |

## 3. Objective and knowledge wording (R5)

### 3.1 Framework index against the same-code statement

Each `paraphrase:` in `specs/framework/unit-N.yaml` was compared with the
reference statement of the same code.

| File | LO count | LO max run | LO median LCS | EK count | EK max run | EK median LCS | EK words | EK words in runs ≥3 | EK with share ≥0.30 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `specs/framework/unit-1.yaml` | 13 | 4 | 0.30 | 40 | 5 | 0.41 | 1271 | 174 (14%) | 4 |
| `specs/framework/unit-2.yaml` | 15 | 2 | 0.29 | 76 | 5 | 0.41 | 2185 | 355 (16%) | 12 |
| `specs/framework/unit-3.yaml` | 16 | 4 | 0.31 | 68 | 5 | 0.45 | 2411 | 503 (21%) | 16 |
| `specs/framework/unit-4.yaml` | 16 | 3 | 0.29 | 71 | 6 | 0.42 | 1686 | 204 (12%) | 6 |
| `specs/framework/unit-5.yaml` | 19 | 3 | 0.33 | 80 | 6 | 0.42 | 2044 | 258 (13%) | 14 |

- All 79 objective paraphrases were read. None shares a run over 4 words with
  its statement (36 share 1 word in a row at most, 30 share 2, 11 share 3,
  2 share 4). Median containment 0.38, median LCS 0.30.
- All 335 knowledge paraphrases were measured. Median containment 0.55, median
  LCS 0.42. Longest run: 1 word in 34, 2 in 91, 3 in 93, 4 in 68, 5 in 46,
  6 in 3. Of 9,597 paraphrase words, 1,494 (15.6%) lie in a run of 3 or more
  shared with the same-code statement and 740 (7.7%) in a run of 4 or more.
- 52 knowledge paraphrases have 30% or more of their words in such runs, 20 have
  40% or more, 4 have 50% or more. Many of the others reorder the source's
  sentences or merge them.
- The framework index is not part of any built artifact: no 8-word sequence
  from it occurs in the app bundle, and the study PDFs carry it only through the
  checklist lines (section 3.3).

### 3.2 Closest knowledge paraphrases

Rows with a share of 0.30 or more in runs of 3 or more, or a run of 6. Sorted by
share. The location is the `paraphrase:` line. These rows are finding S-09.

| Statement | Our paraphrase | Ref. page | Words | Longest run | Share in runs ≥3 | Share in runs ≥4 | Containment | Order (LCS) |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| EK 2.4.C.1 | `specs/framework/unit-2.yaml:546` | 69 | 42 | 5 | 0.57 | 0.21 | 0.82 | 0.45 |
| EK 3.1.B.4 | `specs/framework/unit-3.yaml:69` | 78 | 33 | 5 | 0.52 | 0.52 | 0.65 | 0.41 |
| EK 2.1.D.3 | `specs/framework/unit-2.yaml:166` | 57 | 18 | 5 | 0.50 | 0.50 | 0.75 | 0.62 |
| EK 3.4.A.4 | `specs/framework/unit-3.yaml:286` | 85 | 24 | 5 | 0.50 | 0.38 | 0.78 | 0.37 |
| EK 5.3.A.1 | `specs/framework/unit-5.yaml:387` | 139 | 33 | 5 | 0.48 | 0.27 | 0.61 | 0.43 |
| EK 3.5.D.4 | `specs/framework/unit-3.yaml:490` | 92 | 38 | 5 | 0.47 | 0.24 | 0.67 | 0.62 |
| EK 3.3.B.3 | `specs/framework/unit-3.yaml:247` | 83 | 17 | 5 | 0.47 | 0.29 | 0.80 | 0.73 |
| EK 2.1.F.2 | `specs/framework/unit-2.yaml:250` | 60 | 28 | 4 | 0.46 | 0.14 | 0.73 | 0.67 |
| EK 3.1.C.4 | `specs/framework/unit-3.yaml:116` | 79 | 22 | 5 | 0.45 | 0.45 | 0.75 | 0.69 |
| EK 2.1.E.5 | `specs/framework/unit-2.yaml:228` | 59 | 31 | 4 | 0.45 | 0.26 | 0.65 | 0.50 |
| EK 3.1.A.1 | `specs/framework/unit-3.yaml:19` | 76 | 104 | 5 | 0.44 | 0.23 | 0.69 | 0.37 |
| EK 5.2.C.4 | `specs/framework/unit-5.yaml:271` | 134 | 34 | 4 | 0.44 | 0.35 | 0.65 | 0.60 |
| EK 4.4.C.3 | `specs/framework/unit-4.yaml:677` | 119 | 14 | 3 | 0.43 | 0.00 | 0.60 | 0.60 |
| EK 5.6.B.3 | `specs/framework/unit-5.yaml:717` | 149 | 14 | 3 | 0.43 | 0.00 | 0.82 | 0.73 |
| EK 2.2.A.3 | `specs/framework/unit-2.yaml:315` | 63 | 19 | 5 | 0.42 | 0.26 | 0.73 | 0.73 |
| EK 4.2.A.1 | `specs/framework/unit-4.yaml:214` | 106 | 58 | 6 | 0.41 | 0.24 | 0.63 | 0.50 |
| EK 1.4.B.1 | `specs/framework/unit-1.yaml:252` | 47 | 29 | 5 | 0.41 | 0.31 | 0.62 | 0.19 |
| EK 5.4.A.1 | `specs/framework/unit-5.yaml:482` | 142 | 17 | 4 | 0.41 | 0.24 | 0.55 | 0.50 |
| EK 1.3.B.2 | `specs/framework/unit-1.yaml:168` | 45 | 37 | 5 | 0.41 | 0.24 | 0.76 | 0.52 |
| EK 4.1.A.3 | `specs/framework/unit-4.yaml:40` | 102 | 15 | 3 | 0.40 | 0.00 | 0.50 | 0.38 |
| EK 3.1.A.3 | `specs/framework/unit-3.yaml:33` | 77 | 58 | 5 | 0.40 | 0.09 | 0.58 | 0.35 |
| EK 5.2.C.3 | `specs/framework/unit-5.yaml:265` | 133 | 48 | 5 | 0.40 | 0.27 | 0.70 | 0.69 |
| EK 2.1.D.5 | `specs/framework/unit-2.yaml:179` | 58 | 18 | 4 | 0.39 | 0.22 | 0.45 | 0.45 |
| EK 1.4.B.2 | `specs/framework/unit-1.yaml:258` | 47 | 26 | 4 | 0.38 | 0.15 | 0.50 | 0.32 |
| EK 5.4.A.3 | `specs/framework/unit-5.yaml:500` | 142 | 27 | 4 | 0.37 | 0.15 | 0.36 | 0.35 |
| EK 4.3.D.4 | `specs/framework/unit-4.yaml:554` | 116 | 19 | 4 | 0.37 | 0.21 | 0.82 | 0.73 |
| EK 4.4.C.2 | `specs/framework/unit-4.yaml:668` | 119 | 30 | 4 | 0.37 | 0.27 | 0.63 | 0.63 |
| EK 3.4.B.1 | `specs/framework/unit-3.yaml:297` | 85 | 22 | 5 | 0.36 | 0.23 | 0.80 | 0.33 |
| EK 2.4.A.2 | `specs/framework/unit-2.yaml:494` | 68 | 11 | 4 | 0.36 | 0.36 | 0.57 | 0.57 |
| EK 3.1.A.4 | `specs/framework/unit-3.yaml:40` | 77 | 84 | 5 | 0.36 | 0.29 | 0.76 | 0.46 |
| EK 5.4.C.1 | `specs/framework/unit-5.yaml:565` | 143 | 14 | 5 | 0.36 | 0.36 | 0.89 | 0.89 |
| EK 1.5.A.1 | `specs/framework/unit-1.yaml:285` | 48 | 28 | 4 | 0.36 | 0.14 | 0.53 | 0.45 |
| EK 3.3.A.1 | `specs/framework/unit-3.yaml:212` | 82 | 51 | 4 | 0.35 | 0.16 | 0.64 | 0.53 |
| EK 3.5.C.3 | `specs/framework/unit-3.yaml:452` | 91 | 43 | 5 | 0.35 | 0.21 | 0.67 | 0.39 |
| EK 5.1.B.1 | `specs/framework/unit-5.yaml:51` | 127 | 23 | 4 | 0.35 | 0.35 | 0.80 | 0.83 |
| EK 4.4.A.1 | `specs/framework/unit-4.yaml:576` | 117 | 26 | 5 | 0.35 | 0.35 | 0.73 | 0.41 |
| EK 3.2.A.2 | `specs/framework/unit-3.yaml:154` | 80 | 32 | 4 | 0.34 | 0.25 | 0.59 | 0.62 |
| EK 3.2.A.1 | `specs/framework/unit-3.yaml:147` | 80 | 47 | 5 | 0.34 | 0.28 | 0.68 | 0.50 |
| EK 3.1.A.2 | `specs/framework/unit-3.yaml:26` | 76 | 59 | 4 | 0.34 | 0.14 | 0.77 | 0.50 |
| EK 2.1.B.2 | `specs/framework/unit-2.yaml:79` | 56 | 27 | 5 | 0.33 | 0.33 | 0.56 | 0.28 |
| EK 5.2.A.3 | `specs/framework/unit-5.yaml:201` | 131 | 12 | 4 | 0.33 | 0.33 | 0.44 | 0.44 |
| EK 2.2.A.5 | `specs/framework/unit-2.yaml:328` | 63 | 18 | 3 | 0.33 | 0.00 | 0.67 | 0.67 |
| EK 3.2.A.4 | `specs/framework/unit-3.yaml:167` | 81 | 49 | 5 | 0.33 | 0.27 | 0.79 | 0.66 |
| EK 3.5.A.3 | `specs/framework/unit-3.yaml:392` | 89 | 34 | 4 | 0.32 | 0.24 | 0.70 | 0.62 |
| EK 5.5.A.2 | `specs/framework/unit-5.yaml:617` | 146 | 31 | 4 | 0.32 | 0.13 | 0.57 | 0.59 |
| EK 2.1.G.1 | `specs/framework/unit-2.yaml:268` | 61 | 22 | 4 | 0.32 | 0.18 | 0.69 | 0.43 |
| EK 5.6.C.2 | `specs/framework/unit-5.yaml:738` | 149 | 29 | 3 | 0.31 | 0.00 | 0.47 | 0.50 |
| EK 2.1.B.4 | `specs/framework/unit-2.yaml:91` | 56 | 42 | 4 | 0.31 | 0.10 | 0.64 | 0.45 |
| EK 5.4.B.4 | `specs/framework/unit-5.yaml:543` | 143 | 20 | 6 | 0.30 | 0.30 | 0.43 | 0.36 |
| EK 2.4.A.4 | `specs/framework/unit-2.yaml:506` | 68 | 20 | 3 | 0.30 | 0.00 | 0.78 | 0.67 |
| EK 5.4.C.2 | `specs/framework/unit-5.yaml:576` | 144 | 20 | 3 | 0.30 | 0.00 | 0.77 | 0.60 |
| EK 5.5.A.1 | `specs/framework/unit-5.yaml:610` | 146 | 10 | 3 | 0.30 | 0.00 | 0.57 | 0.57 |
| EK 4.2.D.1 | `specs/framework/unit-4.yaml:397` | 110 | 27 | 6 | 0.22 | 0.22 | 0.36 | 0.33 |

### 3.3 Closest objective paraphrases

Twenty closest by run, then by order. The checklist (`study/checklist.md`,
built as `study/checklist.pdf`) repeats each objective paraphrase word for word
after its code, so every row here is also student-facing.

| Statement | Our paraphrase | Ref. page | Words | Longest run | Share in runs ≥3 | Containment | Order (LCS) |
|---|---|--:|--:|--:|--:|--:|--:|
| LO 3.5.B | `specs/framework/unit-3.yaml:405` | 90 | 12 | 4 | 0.33 | 0.57 | 0.57 |
| LO 1.4.A | `specs/framework/unit-1.yaml:208` | 46 | 16 | 4 | 0.25 | 0.40 | 0.40 |
| LO 5.2.C | `specs/framework/unit-5.yaml:245` | 133 | 12 | 3 | 0.25 | 0.67 | 0.67 |
| LO 5.5.A | `specs/framework/unit-5.yaml:605` | 146 | 13 | 3 | 0.23 | 0.62 | 0.62 |
| LO 4.3.B | `specs/framework/unit-4.yaml:481` | 115 | 13 | 3 | 0.23 | 0.56 | 0.56 |
| LO 3.4.B | `specs/framework/unit-3.yaml:293` | 85 | 17 | 3 | 0.18 | 0.50 | 0.50 |
| LO 3.5.E | `specs/framework/unit-3.yaml:497` | 92 | 16 | 3 | 0.19 | 0.60 | 0.50 |
| LO 5.3.A | `specs/framework/unit-5.yaml:383` | 139 | 7 | 3 | 0.43 | 0.50 | 0.50 |
| LO 1.5.B | `specs/framework/unit-1.yaml:306` | 48 | 15 | 3 | 0.20 | 0.40 | 0.40 |
| LO 5.3.B | `specs/framework/unit-5.yaml:429` | 140 | 10 | 3 | 0.30 | 0.33 | 0.33 |
| LO 5.6.A | `specs/framework/unit-5.yaml:664` | 148 | 12 | 3 | 0.25 | 0.33 | 0.33 |
| LO 1.3.C | `specs/framework/unit-1.yaml:181` | 45 | 17 | 3 | 0.18 | 0.30 | 0.30 |
| LO 3.4.C | `specs/framework/unit-3.yaml:318` | 86 | 11 | 3 | 0.27 | 0.50 | 0.25 |
| LO 2.1.A | `specs/framework/unit-2.yaml:15` | 55 | 7 | 2 | 0.00 | 0.80 | 0.80 |
| LO 3.5.A | `specs/framework/unit-3.yaml:375` | 89 | 9 | 2 | 0.00 | 0.67 | 0.67 |
| LO 4.1.C | `specs/framework/unit-4.yaml:106` | 104 | 15 | 2 | 0.00 | 0.62 | 0.62 |
| LO 1.1.C | `specs/framework/unit-1.yaml:55` | 41 | 9 | 2 | 0.00 | 0.67 | 0.50 |
| LO 4.2.B | `specs/framework/unit-4.yaml:272` | 107 | 7 | 2 | 0.00 | 0.50 | 0.50 |
| LO 5.1.A | `specs/framework/unit-5.yaml:16` | 127 | 17 | 2 | 0.00 | 0.45 | 0.45 |
| LO 3.4.D | `specs/framework/unit-3.yaml:340` | 86 | 11 | 2 | 0.00 | 0.43 | 0.43 |

Objective lines read as tracking the source objective clause by clause
(finding S-08): LO 3.5.B (`specs/framework/unit-3.yaml:405`,
`study/checklist.md:61`), LO 2.1.A (`specs/framework/unit-2.yaml:15`,
`study/checklist.md:31`), LO 5.2.C (`specs/framework/unit-5.yaml:245`,
`study/checklist.md:92`), LO 1.5.A (`specs/framework/unit-1.yaml:281`,
`study/checklist.md:26`).

Checklist lines whose shared run is the code plus the opening three or four
words of our line (the "LO" class in section 2): `study/checklist.md:27`, `:57`,
`:61`, `:64`, `:94`. In four of the five the shared words are the task verb and
a function word or two (note N-05); line 61 continues into the statement and is
part of S-08.

### 3.4 Skills and task verbs

The 16 skill statements (`specs/framework/skills.yaml`, repeated in
`specs/exam-format.md`) and the 5 task-verb definitions were read against p23
and p155. All are reworded; the longest shared run in `skills.yaml` is 3 words.
The four skill category names are used verbatim as labels (note N-10).

## 4. Paraphrase review: 100 passages, 20 per unit

Design and verdict scale are in section 1.5. *Stratum*: guide, guide-table,
glossary, drill-expl (drill explanation), reference, reference-table,
framework-LO, framework-EK, study-other (checklist). *Pick*: top = highest F in
its stratum, random = drawn with seed 102. *F* is blank for framework rows,
which are measured against their own statement instead (LCS and run).

| # | Unit | Stratum | Pick | Our location | Our passage opens | Closest ref. | F | LCS | Run | Verdict |
|--:|--:|---|---|---|---|---|--:|--:|--:|:-:|
| 1 | 1 | guide | top | `study/guides/unit-1.md:163` | A social media message reaches a person … | p13 | 0.46 | 0.38 | 2 | I |
| 2 | 1 | guide | random | `study/guides/unit-1.md:209` | Rows 1–2 fit Mira’s account of Monday. … | p177 | 0.15 | 0.13 | 2 | I |
| 3 | 1 | guide | top | `study/guides/unit-1.md:500` | Denial of service (DoS) deprives authorized users … | p77 (3.1.A.4) | 0.56 | 0.71 | 4 | S |
| 4 | 1 | guide-table | random | `study/guides/unit-1.md:553` | Web pages used for training . Someone … | p47 | 0.13 | 0.12 | 2 | S |
| 5 | 1 | guide | top | `study/guides/unit-1.md:738` | A team can also ask AI to … | p48 (1.5.A.3) | 0.62 | 0.62 | 2 | P |
| 6 | 1 | guide | random | `study/guides/unit-1.md:538` | A phishing message may read as naturally … | p46 (1.4.A.2) | 0.21 | 0.33 | 2 | S |
| 7 | 1 | guide | top | `study/guides/unit-1.md:320` | A special character is a symbol such … | p110 (4.2.D.1) | 0.67 | 0.50 | 1 | I |
| 8 | 1 | guide | random | `study/guides/unit-1.md:504` | A DNS query is a lookup request, … | p77 (3.1.A.4) | 0.21 | 0.29 | 1 | I |
| 9 | 1 | framework-LO | top | `specs/framework/unit-1.yaml:208` | Explain how attackers put AI-powered tools to … | p46 (1.4.A) | – | 0.40 | 4 | P |
| 10 | 1 | framework-EK | top | `specs/framework/unit-1.yaml:168` | Jamming is a wireless denial of service … | p45 (1.3.B.2) | – | 0.52 | 5 | P |
| 11 | 1 | framework-EK | top | `specs/framework/unit-1.yaml:197` | Using a VPN changes who can observe … | p45 (1.3.C.3) | – | 0.56 | 5 | P |
| 12 | 1 | framework-EK | random | `specs/framework/unit-1.yaml:270` | Never take AI output at face value: … | p47 (1.4.B.4) | – | 0.15 | 1 | S |
| 13 | 1 | framework-EK | random | `specs/framework/unit-1.yaml:230` | LLMs can be made to repeat falsehoods … | p47 (1.4.A.4) | – | 0.14 | 3 | S |
| 14 | 1 | glossary | top | `study/glossary.md:312` | - failed login attempts: Failed login attempts … | p177 | 0.50 | 0.56 | 3 | I |
| 15 | 1 | glossary | random | `study/glossary.md:87` | - authenticate identity: To authenticate identity means … | p47 (1.4.B.1) | 0.21 | 0.25 | 2 | I |
| 16 | 1 | drill-expl | top | `study/drills/unit-1/topic-1.1/answers.md:7` | The visitor asks the clerk to open … | p103 | 0.44 | 0.40 | 2 | I |
| 17 | 1 | drill-expl | random | `study/drills/unit-1/topic-1.4/answers.md:5` | The software did the gathering, so it … | p78 | 0.17 | 0.33 | 1 | I |
| 18 | 1 | reference | top | `study/reference/log-indicators.md:189` | Evidence pattern. Many failed sign-ins for one … | p42 | 0.33 | 0.25 | 2 | P |
| 19 | 1 | reference | random | `study/reference/log-indicators.md:202` | Often confused with. A device retrying a … | p105 | 0.21 | 0.20 | 2 | I |
| 20 | 1 | study-other | random | `study/checklist.md:26` | - [ ] LO-1.5.A Explain how security … | p48 | 0.36 | 0.36 | 5 | T |
| 21 | 2 | guide | top | `study/guides/unit-2.md:153` | A cost-effective safeguard costs less to install … | p59 | 0.80 | 0.73 | 10 | T |
| 22 | 2 | guide | random | `study/guides/unit-2.md:302` | A sign-in rule by itself does little … | p85 (3.4.B.1) | 0.15 | 0.22 | 1 | I |
| 23 | 2 | guide | top | `study/guides/unit-2.md:361` | - A privacy screen filter limits how … | p66 | 0.46 | 0.38 | 4 | I |
| 24 | 2 | guide | random | `study/guides/unit-2.md:510` | Mira has hidden account names other than … | p64 (2.2.A.6) | 0.18 | 0.40 | 1 | I |
| 25 | 2 | guide | top | `study/guides/unit-2.md:102` | The value of the target is its … | p58 | 0.75 | 0.75 | 5 | S |
| 26 | 2 | guide | random | `study/guides/unit-2.md:510` | Routine single-person openings there take three to … | p161 | 0.13 | 0.12 | 1 | I |
| 27 | 2 | guide | top | `study/guides/unit-2.md:459` | - A security guard observes an assigned … | p68 (2.4.A.2) | 0.71 | 0.75 | 4 | P |
| 28 | 2 | guide-table | random | `study/guides/unit-2.md:218` | The Data and applications group covers information … | p85 (3.4.B) | 0.20 | 0.17 | 1 | I |
| 29 | 2 | framework-LO | top | `specs/framework/unit-2.yaml:15` | Identify the kinds of social engineering attack | p55 (2.1.A) | – | 0.80 | 2 | T |
| 30 | 2 | framework-EK | top | `specs/framework/unit-2.yaml:315` | Tailgating gets an adversary into a restricted … | p63 (2.2.A.3) | – | 0.73 | 5 | T |
| 31 | 2 | framework-EK | top | `specs/framework/unit-2.yaml:250` | Classified by type, controls are physical (protecting … | p60 (2.1.F.2) | – | 0.67 | 4 | P |
| 32 | 2 | framework-EK | random | `specs/framework/unit-2.yaml:126` | To avoid breaking in repeatedly, the adversary … | p57 (2.1.C.4) | – | 0.29 | 5 | S |
| 33 | 2 | framework-EK | random | `specs/framework/unit-2.yaml:431` | A defender selects a control by first … | p67 (2.3.B.1) | – | 0.38 | 2 | P |
| 34 | 2 | glossary | top | `study/glossary.md:180` | - cost-effective: A cost-effective safeguard costs less … | p59 | 0.73 | 0.62 | 10 | T |
| 35 | 2 | glossary | random | `study/glossary.md:27` | - absolute security: Absolute security would rule … | p59 (2.1.E.5) | 0.38 | 0.33 | 2 | S |
| 36 | 2 | drill-expl | top | `study/drills/unit-2/topic-2.3/answers.md:17` | Match a control to each action the … | p190 | 0.40 | 0.33 | 1 | I |
| 37 | 2 | drill-expl | random | `study/drills/unit-2/topic-2.2/answers.md:19` | The investigation found no outside viewing or … | p90 (3.5.C.2) | 0.20 | 0.33 | 1 | I |
| 38 | 2 | reference | top | `study/reference/log-indicators.md:283` | Each badge swipe is recorded (which badge, … | p69 (2.4.C.3) | 0.52 | 0.54 | 4 | S |
| 39 | 2 | reference | random | `study/reference/log-indicators.md:283` | Evidence pattern. In a door's entry log, … | p69 (2.4.C.3) | 0.32 | 0.29 | 2 | S |
| 40 | 2 | study-other | random | `study/checklist.md:40` | - [ ] LO-2.2.C Rate the risk … | p54 | 0.40 | 0.33 | 3 | S |
| 41 | 3 | guide | top | `study/guides/unit-3.md:87` | A vulnerability scanner automatically checks networks, devices … | p78 (3.1.C.2) | 0.78 | 0.78 | 6 | T |
| 42 | 3 | guide | random | `study/guides/unit-3.md:145` | A separate firewall can satisfy the router … | p80 | 0.31 | 0.25 | 2 | I |
| 43 | 3 | guide | top | `study/guides/unit-3.md:227` | - Network segmentation divides a network into … | p82 (3.3.B.1) | 0.59 | 0.83 | 4 | P |
| 44 | 3 | guide-table | random | `study/guides/unit-3.md:307` | Permit a packet addressed to a particular … | p85 | 0.26 | 0.27 | 1 | I |
| 45 | 3 | guide | top | `study/guides/unit-3.md:524` | - Hybrid detection combines signature matching with … | p91 (3.5.C.3) | 0.80 | 0.86 | 4 | T |
| 46 | 3 | guide | random | `study/guides/unit-3.md:481` | Compare missed harm with the team's capacity … | p89 | 0.08 | 0.12 | 1 | I |
| 47 | 3 | guide | top | `study/guides/unit-3.md:109` | - A vulnerability scanner checks for a … | p78 (3.1.C.2) | 0.71 | 1.00 | 1 | S |
| 48 | 3 | guide | random | `study/guides/unit-3.md:291` | The source belongs to the DMZ, and … | p189 | 0.36 | 0.29 | 1 | I |
| 49 | 3 | framework-LO | top | `specs/framework/unit-3.yaml:405` | Explain how organizations can use AI to … | p90 (3.5.B) | – | 0.57 | 4 | T |
| 50 | 3 | framework-EK | top | `specs/framework/unit-3.yaml:247` | Segments can be given different security policies … | p83 (3.3.B.3) | – | 0.73 | 5 | T |
| 51 | 3 | framework-EK | top | `specs/framework/unit-3.yaml:116` | High network risk means significant damage is … | p79 (3.1.C.4) | – | 0.69 | 5 | T |
| 52 | 3 | framework-EK | random | `specs/framework/unit-3.yaml:63` | Where port security is not enabled, an … | p77 (3.1.B.3) | – | 0.57 | 3 | P |
| 53 | 3 | framework-EK | random | `specs/framework/unit-3.yaml:33` | Credential harvesting relies on a counterfeit login … | p77 (3.1.A.3) | – | 0.35 | 5 | S |
| 54 | 3 | glossary | top | `study/glossary.md:372` | - hybrid detection: Hybrid detection combines signature … | p91 (3.5.C.3) | 0.71 | 0.67 | 4 | T |
| 55 | 3 | glossary | random | `study/glossary.md:44` | - action: The action is what the … | p115 | 0.33 | 0.50 | 1 | I |
| 56 | 3 | drill-expl | top | `study/drills/unit-3/topic-3.2/answers.md:11` | Switch port security can limit the number … | p83 (3.3.B.4) | 0.57 | 0.75 | 3 | P |
| 57 | 3 | drill-expl | random | `study/drills/unit-3/topic-3.5/answers.md:35` | An alert on harmless activity is a … | p91 | 0.19 | 0.25 | 1 | I |
| 58 | 3 | reference-table | top | `study/reference/firewall-tables.md:70` | 2 . Deny . Inbound . TCP … | p158 | 1.00 | 1.00 | 3 | I |
| 59 | 3 | reference | random | `study/reference/log-indicators.md:351` | These checks use traffic, device tables or … | p115 (4.3.B.2) | 0.12 | 0.14 | 1 | I |
| 60 | 3 | study-other | random | `study/checklist.md:58` | - [ ] LO-3.4.C Work out where … | p86 | 0.43 | 0.50 | 3 | S |
| 61 | 4 | guide | top | `study/guides/unit-4.md:72` | - An embedded computer controls part of … | p102 | 0.73 | 0.67 | 3 | P |
| 62 | 4 | guide | random | `study/guides/unit-4.md:164` | Multifactor authentication (MFA) requires at least two … | p47 (1.4.B.2) | 0.35 | 0.23 | 3 | S |
| 63 | 4 | guide | top | `study/guides/unit-4.md:319` | Rule 3 allows it before rule 4 … | p186 | 0.67 | 0.75 | 2 | I |
| 64 | 4 | guide | random | `study/guides/unit-4.md:386` | Consider three entries from the library's equipment … | p99 | 0.17 | 0.17 | 1 | I |
| 65 | 4 | guide | top | `study/guides/unit-4.md:440` | Hybrid detection combines signature matching with anomaly … | p91 (3.5.C.3) | 0.80 | 0.86 | 4 | T |
| 66 | 4 | guide | random | `study/guides/unit-4.md:344` | OS revision 41 falls short of the … | p42 | 0.13 | 0.11 | 1 | I |
| 67 | 4 | guide | top | `study/guides/unit-4.md:330` | - A host-based firewall filters traffic for … | p116 (4.3.D.3) | 0.57 | 0.67 | 4 | S |
| 68 | 4 | guide | random | `study/guides/unit-4.md:217` | A time zone defines a region's local … | p164 | 0.36 | 0.67 | 3 | S |
| 69 | 4 | framework-LO | top | `specs/framework/unit-4.yaml:481` | Explain how signature scanning and quarantine by … | p115 (4.3.B) | – | 0.56 | 3 | P |
| 70 | 4 | framework-EK | top | `specs/framework/unit-4.yaml:554` | Rules can filter by source or destination … | p116 (4.3.D.4) | – | 0.73 | 4 | T |
| 71 | 4 | framework-EK | top | `specs/framework/unit-4.yaml:677` | Signature-based detection rarely generates false positives and … | p119 (4.4.C.3) | – | 0.60 | 3 | P |
| 72 | 4 | framework-EK | random | `specs/framework/unit-4.yaml:464` | Password policy can set minimum or maximum … | p114 (4.3.A.2) | – | 0.57 | 3 | P |
| 73 | 4 | framework-EK | random | `specs/framework/unit-4.yaml:473` | Installation policy can restrict user installations, list … | p115 (4.3.A.3) | – | 0.50 | 3 | P |
| 74 | 4 | glossary | top | `study/glossary.md:289` | - embedded computer: An embedded computer controls … | p102 | 0.62 | 0.50 | 3 | P |
| 75 | 4 | glossary | random | `study/glossary.md:20` | - 5–10 stored hashes: Keeping a password … | p114 | 0.29 | 0.18 | 1 | S |
| 76 | 4 | drill-expl | top | `study/drills/unit-4/topic-4.3/answers.md:45` | Rule 1 blocks TCP traffic on port … | p87 (3.4.D.3) | 0.60 | 0.60 | 2 | I |
| 77 | 4 | drill-expl | random | `study/drills/unit-4/topic-4.3/answers.md:41` | A scan result says nothing about applying … | p155 | 0.22 | 0.29 | 1 | I |
| 78 | 4 | reference | top | `study/reference/crypto-and-hashing.md:216` | A cryptographic hash function (message digest function) … | p106 | 0.60 | 0.68 | 4 | T |
| 79 | 4 | reference-table | random | `study/reference/log-indicators.md:365` | Offline password attacks . Guesses run on … | p107 (4.2.B.2) | 0.33 | 0.25 | 3 | S |
| 80 | 4 | study-other | random | `study/checklist.md:70` | - [ ] LO-4.1.C Explain how common … | p104 | 0.55 | 0.60 | 5 | P |
| 81 | 5 | guide | top | `study/guides/unit-5.md:70` | An entry that fails that check might … | p180 | 0.44 | 0.50 | 0 | I |
| 82 | 5 | guide-table | random | `study/guides/unit-5.md:220` | Traveling to the records office . In … | p131 (5.2.A.2) | 0.26 | 0.21 | 2 | S |
| 83 | 5 | guide | top | `study/guides/unit-5.md:658` | - Symmetric encryption uses the same secret … | p139 (5.3.A.4) | 0.67 | 0.71 | 5 | T |
| 84 | 5 | guide-table | random | `study/guides/unit-5.md:753` | Illustrative secret . Possible values . Approximate … | p149 (5.6.B.1) | 0.22 | 0.29 | 1 | I |
| 85 | 5 | guide | top | `study/guides/unit-5.md:1016` | A single quote (') or double quote … | p150 (5.6.E.1) | 0.60 | 0.50 | 3 | S |
| 86 | 5 | guide-table | random | `study/guides/unit-5.md:1137` | Zsh with the checksum utility . shasum … | p150 (5.6.D.2) | 0.21 | 0.25 | 3 | I |
| 87 | 5 | guide | top | `study/guides/unit-5.md:433` | Data in use are being examined or … | p131 | 0.75 | 0.75 | 5 | T |
| 88 | 5 | guide | random | `study/guides/unit-5.md:656` | - An encryption algorithm gives the procedure … | p139 (5.3.A.2) | 0.50 | 0.43 | 2 | S |
| 89 | 5 | framework-LO | top | `specs/framework/unit-5.yaml:383` | Explain how encryption keeps file contents confidential | p139 (5.3.A) | – | 0.50 | 3 | P |
| 90 | 5 | framework-EK | top | `specs/framework/unit-5.yaml:565` | RSA and elliptic curve cryptography are asymmetric … | p143 (5.4.C.1) | – | 0.89 | 5 | T |
| 91 | 5 | framework-EK | top | `specs/framework/unit-5.yaml:51` | Applications are executable data. Some run on … | p127 (5.1.B.1) | – | 0.83 | 4 | T |
| 92 | 5 | framework-EK | random | `specs/framework/unit-5.yaml:520` | A binary key of n bits gives … | p143 (5.4.B.1) | – | 0.38 | 1 | S |
| 93 | 5 | framework-EK | random | `specs/framework/unit-5.yaml:738` | Some DLP tools, decoys and automated log … | p149 (5.6.C.2) | – | 0.50 | 3 | T |
| 94 | 5 | glossary | top | `study/glossary.md:588` | - PCI DSS: see Payment Card Industry … | p132 | 0.73 | 0.73 | 8 | I |
| 95 | 5 | glossary | random | `study/glossary.md:12` | - --: -- can mark a comment … | p150 (5.6.E.1) | 0.50 | 0.67 | 4 | S |
| 96 | 5 | drill-expl | top | `study/drills/unit-5/topic-5.2/answers.md:47` | The simple security property limits reads above … | p134 (5.2.C.6) | 0.62 | 0.71 | 4 | P |
| 97 | 5 | drill-expl | random | `study/drills/unit-5/topic-5.6/answers.md:9` | The visitor opens the monitored file along … | p103 | 0.40 | 0.33 | 1 | I |
| 98 | 5 | reference-table | top | `study/reference/crypto-and-hashing.md:126` | openssl genrsa . genrsa . Generate an … | p144 | 0.62 | 0.57 | 3 | I |
| 99 | 5 | reference | random | `study/reference/crypto-and-hashing.md:9` | - Need the contents back? Encrypt the … | p141 | 0.25 | 0.25 | 1 | I |
| 100 | 5 | study-other | random | `study/checklist.md:92` | - [ ] LO-5.2.C Determine which access … | p133 | 0.70 | 0.64 | 4 | T |

Verdicts by group:

| Group | I | S | P | T | Total |
|---|--:|--:|--:|--:|--:|
| all / all | 36 | 24 | 20 | 20 | 100 |
| all / random | 24 | 18 | 5 | 3 | 50 |
| all / top | 12 | 6 | 15 | 17 | 50 |
| unit / 1 | 9 | 5 | 5 | 1 | 20 |
| unit / 2 | 7 | 6 | 3 | 4 | 20 |
| unit / 3 | 8 | 3 | 3 | 6 | 20 |
| unit / 4 | 5 | 5 | 7 | 3 | 20 |
| unit / 5 | 7 | 5 | 2 | 6 | 20 |
| drill-expl / random | 5 | 0 | 0 | 0 | 5 |
| drill-expl / top | 3 | 0 | 2 | 0 | 5 |
| framework-EK / random | 0 | 5 | 4 | 1 | 10 |
| framework-EK / top | 0 | 0 | 4 | 6 | 10 |
| framework-LO / top | 0 | 0 | 3 | 2 | 5 |
| glossary / random | 2 | 3 | 0 | 0 | 5 |
| glossary / top | 2 | 0 | 1 | 2 | 5 |
| guide / random | 10 | 4 | 0 | 0 | 14 |
| guide / top | 5 | 5 | 4 | 6 | 20 |
| guide-table / random | 4 | 2 | 0 | 0 | 6 |
| reference / random | 3 | 1 | 0 | 0 | 4 |
| reference / top | 0 | 1 | 1 | 1 | 3 |
| reference-table / random | 0 | 1 | 0 | 0 | 1 |
| reference-table / top | 2 | 0 | 0 | 0 | 2 |
| study-other / random | 0 | 2 | 1 | 2 | 5 |

Reading of the table:

- Twenty passages track. Three of them repeat another: #34 is the glossary
  entry generated from #21, and #54 and #65 are the same definition as #45. That
  leaves 17 distinct tracking passages: 5 guide sentences (#21, #41, #45, #83,
  #87), 1 reference-sheet sentence (#78), 7 knowledge paraphrases in the index
  (#30, #50, #51, #70, #90, #91, #93), 2 objective paraphrases in the index
  (#29, #49) and 2 checklist objective lines (#20, #100).
- No randomly drawn guide, glossary, drill or reference passage tracks a source
  sentence. Tracking in student-facing prose is concentrated in short
  definitional sentences found by ranking.
- Drill explanations: 8 of 10 independent, 2 partly tracking, 0 tracking.

## 5. Worked examples

Every worked example in the five guides: 23 under a "Worked example" heading and
17 set as bold paragraphs, 40 in all. Each was read against the source's
24 illustrative examples, its unit scenarios and its sample questions. All 40
use our own setting (a fictional library, a named staff member, our own hosts
and private address ranges) and our own data. *Similar source example* answers
whether the source has an example with the same scenario; the last column
records any reuse of source particulars inside the example's line range. A
line range runs from the example's first line to the line before the next
heading, so it can include the key-term list that follows the example.

| # | Our location | Title or opening | Words | Similar source example | Source particulars reused inside or beside it |
|--:|---|---|--:|:-:|---|
| 1 | `study/guides/unit-1.md:58–92` | Read the message twice | 313 | no | none |
| 2 | `study/guides/unit-1.md:183–243` | Which rows belong together? | 568 | no | none |
| 3 | `study/guides/unit-1.md:392–417` | Inspect a network name | 162 | no | none |
| 4 | `study/guides/unit-1.md:564–597` | Check the speaker and the claim separately | 336 | no | none |
| 5 | `study/guides/unit-1.md:723–787` | Test the warning before trusting it | 553 | no | none |
| 6 | `study/guides/unit-2.md:73–87` | Reconstruct a night at Pinecross | 277 | no | none |
| 7 | `study/guides/unit-2.md:109–118` | Two risks competing for one repair slot | 111 | no | none |
| 8 | `study/guides/unit-2.md:135–138` | Put a price on annual risk | 87 | no | none |
| 9 | `study/guides/unit-2.md:186–195` | Classify the action in each work order | 112 | no | none |
| 10 | `study/guides/unit-2.md:257–266` | Three accounts of one doorway | 150 | no | none |
| 11 | `study/guides/unit-2.md:314–325` | Mira's walk-through notes | 252 | no | none |
| 12 | `study/guides/unit-2.md:364–374` | Write two tiers of the desk policy | 218 | no | none |
| 13 | `study/guides/unit-2.md:392–402` | Read a door decision | 140 | no | none |
| 14 | `study/guides/unit-2.md:410–431` | Follow a power interruption | 325 | no | none |
| 15 | `study/guides/unit-2.md:463–468` | Two uses for one camera | 126 | no | none |
| 16 | `study/guides/unit-2.md:478–492` | Compare positions before buying equipment | 351 | no | none |
| 17 | `study/guides/unit-2.md:508–529` | The long opening | 442 | no | none |
| 18 | `study/guides/unit-3.md:85–113` | Write a risk finding | 550 | no | none |
| 19 | `study/guides/unit-3.md:160–190` | Review a staff wireless installation | 650 | no | none |
| 20 | `study/guides/unit-3.md:233–268` | Can a tablet reach the loans? | 597 | no | none |
| 21 | `study/guides/unit-3.md:356–420` | Write and trace the preview rules | 866 | partly | Scenario, addresses and rule set are ours. The rule sentences use the course's rule notation and the same two services as the source's rule examples (pp86–87); note N-08. |
| 22 | `study/guides/unit-3.md:464–490` | How many alerts will Mira see? | 412 | no | none |
| 23 | `study/guides/unit-3.md:491–529` | Choose a detector for each network | 740 | no | none |
| 24 | `study/guides/unit-3.md:530–596` | Find the change in the logs | 1062 | no | none |
| 25 | `study/guides/unit-4.md:54–94` | Record a defensible risk rating | 825 | no | The aside at line 66 inside the example restates a source illustrative example (p105); finding S-10. |
| 26 | `study/guides/unit-4.md:185–236` | Configure the editing desk | 1009 | no | none |
| 27 | `study/guides/unit-4.md:276–288` | Compare the desk with policy | 242 | no | none |
| 28 | `study/guides/unit-4.md:289–346` | Which transfers can leave the desk? | 933 | no | Scenario and rules are ours. The rule table at line 302 uses the column arrangement of the source's host rule table (p165); finding S-16. |
| 29 | `study/guides/unit-4.md:404–460` | Reconstruct the evening session | 1008 | no | none |
| 30 | `study/guides/unit-5.md:29–58` | (inline) A speaker authorizes release of an interview next … | 252 | no | none |
| 31 | `study/guides/unit-5.md:119–208` | Write the risk entry | 824 | no | Scenario is ours. Lines 144–148 restate a source illustrative example (p130); finding S-11. The key-term entry at 174–175 after the example uses the source's traversal example (p129); finding S-12. |
| 32 | `study/guides/unit-5.md:272–297` | Why can Mira edit? | 325 | no | none |
| 33 | `study/guides/unit-5.md:380–427` | (inline) Set the whole mode to 640, add group … | 196 | no | Our own starting mode and steps. The command block at 408–415 includes the source's symbolic-mode example command with the source's file name (p136); finding S-13. |
| 34 | `study/guides/unit-5.md:559–577` | (inline) The library's recorder produces a test fragment of … | 172 | no | none |
| 35 | `study/guides/unit-5.md:578–691` | Recover a disposable file | 821 | no | Scenario is ours. Lines 588–589 show the source's two commands with the source's input name and password (p140); finding S-14. The runnable block uses our own values. |
| 36 | `study/guides/unit-5.md:725–743` | (inline) Now Mira must return a private collection number. … | 167 | no | none |
| 37 | `study/guides/unit-5.md:773–888` | Follow a small file through RSA | 899 | no | Scenario is ours. Lines 793–796 show the source's four commands with the source's key and input file names (p144); finding S-14. |
| 38 | `study/guides/unit-5.md:974–1050` | Review a batch of release slips | 716 | no | none |
| 39 | `study/guides/unit-5.md:1060–1095` | (inline) Mira normally uses desk-01 in the library from … | 350 | no | none |
| 40 | `study/guides/unit-5.md:1122–1189` | Compare a trusted digest with a fresh reading | 434 | no | Scenario and file name are ours. The command table lists the three hash tools in the source's order (p150); note N-09. |

Source illustrative examples that are not retold anywhere in our files: the
activist-defacement example and the two rating-scale lists (p58), three
physical-risk examples (p65), three network-risk examples (p79), the outbound
file-transfer example (p116), the role, rule and discretionary access examples
(pp133–134) and the key-length comparisons (p143). Two data-risk examples
(p130) and two device-risk examples (p105) appear only as one-line summaries in
the index (finding S-15).

## 6. Figures

Every file in `study/assets/` was rendered and viewed beside the reference's 13
figures (pp62, 84, 88, 94, 111, 112, 113, 137, 138, 141, 145). Comparison is by
eye. A redraw means the same composition, shapes and labels in the same
arrangement.

| Our figure | Subject | Source figure on the same subject | Redraws it? | Remarks |
|---|---|---|:-:|---|
| `study/assets/unit-1-privacy.svg` | what an observer on a shared network can see | none | no | |
| `study/assets/unit-2-attack-phases.svg` | phases of an attack | none (the phases are named in text only) | no | six phase names are course terms |
| `study/assets/unit-2-defense-layers.svg` | layered defence | p62 | no | different composition and no per-layer lists; shares the six layer names in the source's order (5-word run at SVG lines 3 and 16); note N-06 |
| `study/assets/unit-2-library-floorplan.svg` | our library's floor plan | none | no | |
| `study/assets/unit-3-alert-threshold.svg` | alert threshold on a number line | p94 covers detection, in a different form | no | |
| `study/assets/unit-3-arp-poisoning.svg` | address-table poisoning | none | no | |
| `study/assets/unit-3-segments.svg` | network segments | p84 | no | different topology, shapes and labels |
| `study/assets/unit-4-first-match.svg` | first matching firewall rule | p88 covers firewalls, in a different form | no | |
| `study/assets/unit-4-password-checks.svg` | online and offline password guessing | p112 covers two other attack types | no | |
| `study/assets/unit-4-salted-hashing.svg` | salted hashing | p111, p113 | no | uses the common input–function–output row idiom also seen in the source; content and labels differ; note N-06 |
| `study/assets/unit-5/levels.svg` | clearance levels | p138 | no | ours is a table, not a diagram |
| `study/assets/unit-5/permission-string.svg` | reading a permission string | none | no | the mode shown is one of the source's three example modes (see S-13); note N-06 |
| `study/assets/unit-5/public-key-flow.svg` | public-key encryption steps | p145 | no | different layout and step structure |
| `study/assets/unit-5/traversal-climb.svg` | directory traversal | none | no | visualises the source's traversal example with the same starting folder, path and target; finding S-12 |

## 7. Tables: selection and arrangement

| Our table | Source counterpart | Selection or arrangement beyond what the facts dictate? | Finding |
|---|---|---|---|
| Network firewall rule tables: `specs/calibration.yaml:70` (field order), `study/reference/firewall-tables.md:67`, `:104`, `study/drills/unit-3/topic-3.4/worksheet.md:22`, all 40 files of `study/drills/generated/rule-swap/` and `packet-trace/` | sample rule table, p158 | Yes. Same six columns in the same order; two labels reworded. In some generated tables the first rule also equals the source table's first rule (runs of 7 to 9 words, section 2.7 rows 39–42). `study/guides/unit-3.md:364` uses a different column order. | S-16 |
| Host firewall rule tables: `specs/calibration.yaml:76`, `study/guides/unit-4.md:302`, `study/drills/unit-4/topic-4.3/items/q04.yaml:17`, `study/drills/unit-4/topic-4.3/worksheet.md:74` | sample rule table, p165 | Yes. Same seven columns in the same order; the last label is renamed in the guide. | S-16 |
| Log and exhibit line shapes: `specs/calibration.yaml` `formats`, `study/reference/log-indicators.md:306–308`, `:324–326` and the other exhibits in that file | sample exhibits, pp161–162, 168–170 | Yes, as formats. Numbered-row prefix, the simplified firewall-log key set and key order, the address-resolution reply line shape and the bracketed-timestamp web log follow the source's exhibits. Hosts, addresses, times and events are ours. | S-17 |
| Numeric permission examples: `study/guides/unit-5.md:352–356`, `study/reference/crypto-and-hashing.md:296–298` | three examples under EK 5.2.D.6, p135 | Yes. The three rows are the source's three example modes in the source's order with the source's file name; the result and explanation columns are ours. | S-13 |
| Policy table: `study/guides/unit-3.md:138–143` | four policies in EK 3.2.A.1–4, p80 | Rows follow the source's order of the four named policies; columns and cell text are ours. | N-07 |
| Hash command table: `study/guides/unit-5.md:1131–1135` | three commands, p150 | Same three tools in the source's order with our own file name. `study/reference/crypto-and-hashing.md:172–174` uses another order and the source's file name. | N-09, S-14 |
| Section, skill and task-verb tables: `specs/exam-format.md` | pp23, 153, 155 | No. Facts with reworded cells; the section table's column order differs from the source's. | – |
| Unit list with class periods: `study/plan.md:9–11`, `study/README.md:12–16` | unit overview pages | No. Titles (R5) and counts. | – |
| Detection comparison table: `study/reference/log-indicators.md:375` | none | No source table. | – |
| Attack-indicator tables: `study/reference/log-indicators.md:351–365` | knowledge statements under LO 3.5.E, pp92–93 | Selection follows the attacks the course names; cell text is ours except the cell in S-03. | S-03 |
| Per-question sample metadata and scoring criteria: `specs/calibration.yaml` | sample questions and scoring guidelines, pp156–191 | Records the structure of the source's sample set (objective, skill, stimulus kind, word counts) and 14 reworded criteria. Belongs to #103. | N-12 |

## 8. Text found only in built files

**Study PDFs.** The 136 PDFs hold 188,609 words. Every 3-word sequence was
looked up in the study and spec sources. 8,381 words (4.4%) in 1,923 spans have
no match:

| Kind | Spans | Words | Where | Origin |
|---|--:|--:|---|---|
| Running heads and titles: "Study guide", "Reference" or "Practice", the document name and the page number; "N problems", "Problem N" | 1,339 | 2,486 | every page of every study PDF, for example `study/unit-1.pdf` p2, `study/glossary.pdf` p1, `study/chmod-seed-01-12.pdf` p1, `study/permissions.pdf` p1 | `tools/apcy/pdf/study.py:86–92`, `tools/apcy/pdf/booklet.latex:22` |
| Table cells read column by column, so known words appear in a new order | 549 | 5,835 | mainly the generated rule-table drills, for example `study/packet-trace-seed-08-12.pdf` p1, `study/rule-swap-seed-04-12.pdf` p1 | extraction order; every word is in the source file |
| Words split or fused by line wrapping | 35 | 60 | `study/file-access-seed-02-12.pdf` p2, `study/log-indicators.pdf` p1–2, `study/permissions.pdf` p1, `study/unit-5.pdf` p3 and p11, `study/topic-4.4.pdf` p2, `study/unit-4.pdf` p14, `study/crypto-and-hashing.pdf` p2 | extraction; no new word |

No sentence or phrase of prose exists only in a study PDF. The PDFs print the
`[coverage: …]` tags as they stand in the sources. Against the reference, the
only runs that exist in a PDF and not in its source are line-wrap pieces of
commands (`study/crypto-and-hashing.pdf` p2) and the piece of the 10-word run
in `study/unit-2.pdf` p6.

**App bundle.** No study or framework text is in the app: no 8-word sequence
from the guides, reference sheets, glossary, checklist, plan or framework index
occurs in `app.js`, `index.html`, `exams/catalog.js` or the licence files. Text
in the bundle that is in no study or spec source:

| Text | Location | Origin |
|---|---|---|
| Third-party licence texts | `THIRD-PARTY-LICENSES.txt`, `fonts/*/OFL.txt` | upstream licences |
| Bundled library code and the app's interface strings | `app.js`, `index.html` | app sources outside `study/` and `specs/`; not itemised string by string (section 11) |
| Exam data, re-serialised | `exams/exam-N.questions.js`, `exams/exam-N.answers.js`, `exams/catalog.js` | exam sources; #103 |

## 9. Titles used as identifiers (R5): expected matches, not findings

The 5 unit titles and 24 topic titles are used verbatim as identifiers at the
places below (title fields, headings, in-page link targets, unit lists). The
guides join a two-part topic title with a middle dot where the source uses a
colon. Guide headings below topic level are our own. The glossary's link labels
and the built PDFs repeat the same headings. In section 2 these are the 24
"Title" runs in source files and 17 in study PDFs; titles shorter than six
words do not form a counted run.

| Id | Title words | Used as identifier at |
|---|--:|---|
| Unit 1 | 3 | `specs/framework/unit-1.yaml:4`, `study/README.md:12`, `study/checklist.md:13`, `study/guides/unit-1.md:3`, `study/guides/unit-1.md:7`, `study/plan.md:9`, `study/plan.md:17` |
| Topic 1.1 | 3 | `specs/framework/unit-1.yaml:9`, `study/guides/unit-1.md:27`, `study/guides/unit-1.md:33` |
| Topic 1.2 | 3 | `specs/framework/unit-1.yaml:76`, `study/guides/unit-1.md:28`, `study/guides/unit-1.md:181`, `study/guides/unit-1.md:749` |
| Topic 1.3 | 5 | `specs/framework/unit-1.yaml:136`, `study/guides/unit-1.md:29`, `study/guides/unit-1.md:335` |
| Topic 1.4 | 3 | `specs/framework/unit-1.yaml:202`, `study/guides/unit-1.md:30`, `study/guides/unit-1.md:512` |
| Topic 1.5 | 5 | `specs/framework/unit-1.yaml:275`, `study/guides/unit-1.md:31`, `study/guides/unit-1.md:690` |
| Unit 2 | 2 | `specs/framework/unit-2.yaml:4`, `study/README.md:13`, `study/checklist.md:29`, `study/guides/unit-2.md:3`, `study/guides/unit-2.md:7`, `study/plan.md:9`, `study/plan.md:18` |
| Topic 2.1 | 2 | `specs/framework/unit-2.yaml:9`, `study/guides/unit-2.md:15` |
| Topic 2.2 | 4 | `specs/framework/unit-2.yaml:292`, `study/guides/unit-2.md:243` |
| Topic 2.3 | 3 | `specs/framework/unit-2.yaml:405`, `study/guides/unit-2.md:342` |
| Topic 2.4 | 3 | `specs/framework/unit-2.yaml:478`, `study/guides/unit-2.md:448` |
| Unit 3 | 2 | `specs/framework/unit-3.yaml:4`, `study/README.md:14`, `study/checklist.md:47`, `study/guides/unit-3.md:3`, `study/guides/unit-3.md:7`, `study/plan.md:10`, `study/plan.md:20` |
| Topic 3.1 | 4 | `specs/framework/unit-3.yaml:9`, `study/guides/unit-3.md:15`, `study/guides/unit-3.md:23` |
| Topic 3.2 | 7 | `specs/framework/unit-3.yaml:137`, `study/guides/unit-3.md:16`, `study/guides/unit-3.md:130` |
| Topic 3.3 | 3 | `specs/framework/unit-3.yaml:202`, `study/guides/unit-3.md:17`, `study/guides/unit-3.md:205` |
| Topic 3.4 | 3 | `specs/framework/unit-3.yaml:258`, `study/guides/unit-3.md:18`, `study/guides/unit-3.md:295` |
| Topic 3.5 | 3 | `specs/framework/unit-3.yaml:369`, `study/guides/unit-3.md:19`, `study/guides/unit-3.md:437` |
| Unit 4 | 2 | `specs/framework/unit-4.yaml:4`, `study/README.md:15`, `study/checklist.md:66`, `study/guides/unit-4.md:3`, `study/guides/unit-4.md:7`, `study/plan.md:10`, `study/plan.md:19` |
| Topic 4.1 | 4 | `specs/framework/unit-4.yaml:9`, `study/guides/unit-4.md:13` |
| Topic 4.2 | 1 | `specs/framework/unit-4.yaml:203`, `study/guides/unit-4.md:95` |
| Topic 4.3 | 2 | `specs/framework/unit-4.yaml:445`, `study/guides/unit-4.md:237` |
| Topic 4.4 | 4 | `specs/framework/unit-4.yaml:565`, `study/guides/unit-4.md:347` |
| Unit 5 | 4 | `specs/framework/unit-5.yaml:4`, `study/README.md:16`, `study/checklist.md:85`, `study/guides/unit-5.md:3`, `study/guides/unit-5.md:7`, `study/plan.md:11`, `study/plan.md:21` |
| Topic 5.1 | 6 | `specs/framework/unit-5.yaml:9`, `study/guides/unit-5.md:22` |
| Topic 5.2 | 9 | `specs/framework/unit-5.yaml:171`, `study/guides/unit-5.md:209` |
| Topic 5.3 | 5 | `specs/framework/unit-5.yaml:376`, `study/guides/unit-5.md:501` |
| Topic 5.4 | 2 | `specs/framework/unit-5.yaml:470`, `study/guides/unit-5.md:692` |
| Topic 5.5 | 2 | `specs/framework/unit-5.yaml:598`, `study/guides/unit-5.md:889` |
| Topic 5.6 | 6 | `specs/framework/unit-5.yaml:657`, `study/guides/unit-5.md:1051` |

Other source labels used as identifiers, which R5 does not name (note N-10):
the four skill category names (`specs/framework/skills.yaml` `category_title`,
`specs/exam-format.md:15–16`) and the name of the Section II question
(`specs/exam-format.md:38`).

## 10. Findings

Each row is written so that it can be acted on without the reference. *Our
location* quotes our text only.

### 10.1 Blocking

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| B-01 | blocking | EK wording carried into shipped text (R5) | `study/guides/unit-2.md:153`, the second sentence of the key-term entry ("A **cost-effective** safeguard costs less … over the same period."). Derived: `study/glossary.md:180`. Built: `study/unit-2.pdf` p6, `study/glossary.pdf` p8. | p59, EK 2.1.E.6, second sentence | Shared run of 10 words. 13 of the source sentence's 16 words occur in ours in the same order (81%). F 0.80. | Our definition of a cost-effective safeguard is the source's knowledge sentence with its subject swapped and a short tail added. It is not a paraphrase in the sense of R5. The whole sentence needs to be rebuilt from the idea, with its own structure, in the guide; the glossary entry and both PDFs are generated from the guide and follow it. The index paraphrase of the same statement (`specs/framework/unit-2.yaml:234`) shares at most 2 words in a row and is not affected. |

### 10.2 Should review

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| S-01 | should-review | shared prose run | `study/guides/unit-3.md:337`, first sentence ("Administrators write an ordered set of rules called an access control list (ACL)."). Built: `study/unit-3.pdf` p12. | p85, EK 3.4.B.1 | Run of 9 words, 5 of them a term with its abbreviation. 10 of our 13 words are in the source's order. | The sentence that introduces the rule list keeps the source's phrase around the term. The term itself is expected; the four words leading into it are the source's. |
| S-02 | should-review | shared prose run | `study/guides/unit-3.md:325`, fourth sentence ("Place a firewall at every point where traffic crosses between the internal network and the public internet."). Built: `study/unit-3.pdf` p11. | p86, EK 3.4.C.3 | Run of 8 words. 9 of our 17 words in the source's order. | The second half of the sentence, naming the two sides of the boundary, is the source's phrase. |
| S-03 | should-review | shared prose run | `study/reference/log-indicators.md:356`, second cell of the Smurf row ("A sudden surge of ICMP requests sent to the network's broadcast address"). Built: `study/log-indicators.pdf` p4. | p92, EK 3.5.E.6 | Run of 8 words. 10 of the cell's 12 words in the source's order. | The indicator cell is close to the source's wording of the same indicator; only its first words differ. |
| S-04 | should-review | shared prose run; sentence tracks source | `study/guides/unit-3.md:87`, first sentence ("A vulnerability scanner automatically checks networks, devices and applications for known weaknesses."). Built: `study/unit-3.pdf` p3. | p78, EK 3.1.C.2 | Run of 6 words. F 0.78. 7 of our 12 words in the source's order. | The sentence follows the source's sentence about scanners in the same order, with the three-item list unchanged and the remaining words swapped for synonyms. |
| S-05 | should-review | sentence tracks source | The definition "**Hybrid detection** combines signature matching with anomaly detection." at `study/guides/unit-3.md:524`, `study/guides/unit-4.md:440` (third sentence) and `study/glossary.md:372`. Built: `study/unit-3.pdf`, `study/unit-4.pdf`, `study/glossary.pdf`. | p91, EK 3.5.C.3 | F 0.80, LCS 0.86, run 4. | A one-clause definition with the source's subject, verb position and object order; three words differ. It appears three times in sources. |
| S-06 | should-review | sentence tracks source | `study/reference/crypto-and-hashing.md:216`, both sentences ("A cryptographic hash function (message digest function) feeds data … RIPEMD-160."). Built: `study/crypto-and-hashing.pdf` p3. Same content in the index at `specs/framework/unit-4.yaml:214–216`. | p106, EK 4.2.A.1 | First sentence F 0.60, LCS 0.68, run 4. Second sentence: all six algorithm names are the source's, in its order (7-token run on the first four). | The definition follows the source statement clause for clause (the two names of the function, the input of any size, the fixed-length output, its three names), and the list of example algorithms that follows keeps the source's selection and order. |
| S-07 | should-review | sentence tracks source (short definitions) | `study/guides/unit-5.md:433` ("**Data in use** are being examined or processed."); `study/guides/unit-5.md:658` ("**Symmetric encryption** uses the same secret key to encrypt and decrypt."); `study/guides/unit-2.md:459` ("A **security guard** observes an assigned area and can respond to suspicious activity."); `study/guides/unit-2.md:102`, second sentence ("The **value of the target** is its appeal to the adversary."); `study/guides/unit-4.md:72`, first sentence ("An **embedded computer** controls part of a larger machine."). Each is repeated in `study/glossary.md` and the matching PDFs. | p131; p139 EK 5.3.A.4; p68 EK 2.4.A.2; p58; p102 | F 0.75, run 5; F 0.67, run 5; F 0.71, run 4; F 0.75, run 5; F 0.73, run 3. | Five one-clause key-term definitions that keep the source sentence's order and most of its content words. Each is short, so the shared runs stay under six words. |
| S-08 | should-review | LO wording (R5) | LO 3.5.B: `specs/framework/unit-3.yaml:405`, `study/checklist.md:61` ("Explain how organizations can use AI to detect and respond to threats."). LO 2.1.A: `specs/framework/unit-2.yaml:15`, `study/checklist.md:31`. LO 5.2.C: `specs/framework/unit-5.yaml:245`, `study/checklist.md:92`. LO 1.5.A: `specs/framework/unit-1.yaml:281`, `study/checklist.md:26`. Built: `study/checklist.pdf` p1–3. | p90; p55; p133; p48 | LO 3.5.B: run of 4 after the code (7 with it), LCS 0.57. LO 2.1.A: LCS 0.80, every content word of the source objective appears in ours in order. LO 5.2.C: LCS 0.67, run 3. LO 1.5.A: LCS 0.40, run 2. | Four objective lines follow the source objective's clause order with words swapped. R5 asks for objective text to be paraphrased; these are the closest of the 79 and the owner may want them looked at. The other 75 objective lines read as reworded. |
| S-09 | should-review | EK wording in the framework index (R5) | The `paraphrase:` lines listed in section 3.2. Closest: EK 2.4.C.1 `specs/framework/unit-2.yaml:546`, EK 3.1.B.4 `specs/framework/unit-3.yaml:69`, EK 2.1.D.3 `specs/framework/unit-2.yaml:166`, EK 3.4.A.4 `specs/framework/unit-3.yaml:286`. | the same-code statement on the page given in section 3.2 | 20 paraphrases have 40% or more of their words in runs of 3 or more shared with their statement; 4 have 50% or more. Longest run 6. | These index entries keep the source statement's sentence order and much of its phrasing between changed words. The index is not shipped in the PDFs or the app, but the guides are written from it and R5 applies to it. |
| S-10 | should-review | retold source example | `study/guides/unit-4.md:66` ("**Course convention.** The framework places one employee laptop with Telnet open on port 23 in the low tier. …"). Built: `study/unit-4.pdf`. | p105, the example under EK 4.1.D.4 | Same device, service, port number and rating as the source's example. | The aside restates one of the source's illustrative examples with all its particulars and attributes it to the framework. The surrounding worked example is ours. |
| S-11 | should-review | retold source example | `study/guides/unit-5.md:144–148` ("One course example may surprise you. The framework rates an executive's private memos on an open, unencrypted share **low risk**. …"). Built: `study/unit-5.pdf`. | p130, the example under EK 5.1.C.4 | Same data, owner, storage condition and rating as the source's example. | The paragraph restates a source illustrative example and then comments on it. |
| S-12 | should-review | retold source example | `study/guides/unit-5.md:174–175` (key-term entry beginning "In the traversal example, the relative path …") and the figure `study/assets/unit-5/traversal-climb.svg`. Built: `study/unit-5.pdf`. Index: `specs/framework/unit-5.yaml:124–128`. | p129, the example under EK 5.1.B.10 | Same starting folder, same three-level relative path and same target file as the source's example. | The key-term entry and the figure use the source's own traversal example rather than one of ours. The figure's drawing is original; what it depicts is the source's example. |
| S-13 | should-review | example selection and arrangement | `study/guides/unit-5.md:354–356` (three table rows) and `study/reference/crypto-and-hashing.md:296–298` (three list items); `study/guides/unit-5.md:410` (`chmod ug+rx testfile`); index `specs/framework/unit-5.yaml:356–358`. Built: `study/unit-5.pdf`, `study/crypto-and-hashing.pdf` p4. | p135 EK 5.2.D.6; p136 EK 5.2.D.7 | The three numeric modes, their order and the file name equal the source's three examples. The symbolic command and its file name equal the source's example. | Of all possible modes, the table and the list show exactly the source's three, in its order, on its file name. The explanations beside them are ours. |
| S-14 | should-review | example command arguments | `study/reference/crypto-and-hashing.md:77–78`, `:100–101`, `:118–121`, `:152–153`, `:172–174`; `study/guides/unit-5.md:588–589`, `:793–796`; `specs/framework/unit-5.yaml:465–466`, `:591–594`; `study/drills/unit-5/topic-5.3/items/q02.yaml:17`, `study/drills/unit-5/topic-5.3/worksheet.md:20`. Built: `study/crypto-and-hashing.pdf` p1–2, `study/unit-5.pdf` p10 and p14, `study/topic-5.3.pdf` p1. | p140, p144, p150 | Command runs of 6 to 13 words (section 2.7 rows 64–67, 69–76, 79, 84–87). The 13-word runs are the longest runs in shipped text. | The encryption, key-pair and hash commands are shown with the source's own argument values. The reference sheet and the index use the source's input, output and key file names and its example password throughout, including the source's differing name for the decrypted output. The guide keeps the source's input name, key file names, password and decrypted-output name and uses its own name for the encrypted file. The command forms are methods of operation (Constraint 7); the argument values are the source's choices. The runnable blocks at `study/guides/unit-5.md:606–607` already use our own values. |
| S-15 | should-review | source examples stored in the index | `specs/framework/unit-3.yaml:354–355`, `:363–364` (`commands:` fields); `specs/framework/unit-4.yaml:178–201` (`paraphrase:` and `classification:` fields naming "the framework's example"); `specs/framework/unit-5.yaml:124–128`, `:151–169`. | pp86–87, p105, pp129–130 | Rule examples identical to the source's, one including the source's address block (run of 11). Six one-line summaries of source illustrative examples. | The index records the source's illustrative examples as data: the exact example rules, and short summaries of the device-risk and data-risk examples. A clean-room author reading the index receives those examples. S-10 to S-12 show three of them reaching the guides. |
| S-16 | should-review | table arrangement | Field lists `specs/calibration.yaml:70` and `:76`; `study/reference/firewall-tables.md:67`, `:104`; `study/guides/unit-4.md:302`; `study/drills/unit-3/topic-3.4/worksheet.md:22`; `study/drills/unit-4/topic-4.3/items/q04.yaml:17`, `study/drills/unit-4/topic-4.3/worksheet.md:74`; every file in `study/drills/generated/rule-swap/` and `study/drills/generated/packet-trace/`. | p158 and p165, the two sample rule tables | Same six columns in the same order (network) and same seven in the same order (host). 62 header-row runs of 6 to 9 words in source files. | Our rule tables adopt the column set and column order of the source's two sample tables. `study/guides/unit-3.md:364` shows that another order works for the same facts. Whether a column order is a method of operation is the owner's call. |
| S-17 | should-review | exhibit line format | `specs/calibration.yaml`, `formats` block; `study/reference/log-indicators.md:306–308`, `:324–326` and the other log exhibits in that file; `study/drills/unit-3/topic-3.5/worksheet.md:33–34` and its item and answer files. | pp161–162, pp168–170, the sample exhibits | 7-word run on the firewall-log keys (section 2.7 row 78). Line shapes compared by reading. | Our log exhibits follow the line shapes of the source's sample exhibits: the row-number prefix, the simplified firewall-log keys and their order, the address-resolution reply line, the bracketed-timestamp web log. All values are ours. Real tools produce similar lines, but the simplifications match the source's. |

### 10.3 Notes

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| N-01 | note | named terms | Section 2.7 rows 17–38: act names with years, a standard, spelled-out abbreviations and one algorithm list, in the guides, glossary, reference sheets and index. | pp18, 62, 81, 89, 91, 104, 106, 117, 118, 132, 133, 143 | 22 distinct runs of 6 to 9 words. | Expected. Each is a name or a term with its abbreviation, sometimes with an article or one adjoining word. Two include one word beyond the term: `study/guides/unit-5.md:451` with `study/glossary.md:709`, and `study/glossary.md:391`. |
| N-02 | note | code lists | `specs/calibration.yaml:138–139`, `specs/exam-format.md:43`, four drill item files (section 2.7 rows 89–95). | p174 and the topic pages | Runs of 8 to 45 tokens made of codes. | Lists of objective and skill codes. Facts about which codes the sample set covers; no prose. |
| N-03 | note | list order | `specs/framework/unit-1.yaml:153` (`terms:` list of adversary motivations). | p44 | Run of 7 words across list items. | The six motivations are listed in the source's order. `study/guides/unit-1.md:488–490` defines them in the same order with our own definitions. |
| N-04 | note | short prose runs | `specs/framework/unit-4.yaml:397`; `specs/framework/unit-5.yaml:543` with `study/guides/unit-5.md:762`; `specs/framework/unit-5.yaml:848`; `study/guides/unit-4.md:219` with `study/glossary.md:19` and `:41`. | pp110, 143, 140, 110 | Runs of exactly 6 words (section 2.7 rows 7–9, 11). | Four six-word phrases inside otherwise reworded sentences. One is a numeric range with its unit. |
| N-05 | note | objective-line openers | `study/checklist.md:27`, `:57`, `:64`, `:94`. | the matching objective | Code plus 3 opening words. | The shared words are the task verb and function words that begin many objectives. |
| N-06 | note | figures | `study/assets/unit-2-defense-layers.svg`, `study/assets/unit-4-salted-hashing.svg`, `study/assets/unit-5/permission-string.svg`. | p62; pp111, 113; p135 | See section 6. | Not redraws. One shares layer names in order, one a common diagram idiom, one an example mode. |
| N-07 | note | table row order | `study/guides/unit-3.md:138–143`. | p80 | Four rows in the source's order. | A table of the four named policies. Columns and cells are ours. |
| N-08 | note | rule notation | `study/guides/unit-3.md:356–420`, `:433`; `study/reference/firewall-tables.md:33`, `:38`. | pp86–87 | Runs of 6 words in rule sentences (section 2.7 rows 81–83). | Our rule sentences use the course's rule notation, and the worked example uses the same two services as the source's rule examples, with our own addresses and rule sets. Notation is a method of operation (Constraint 7). |
| N-09 | note | table row order | `study/guides/unit-5.md:1131–1135`. | p150 | Three rows in the source's order. | The three hash tools appear in the source's order with our own file name. |
| N-10 | note | labels outside R5 | Skill category names in `specs/framework/skills.yaml` (`category_title`) and `specs/exam-format.md:15–16`; the Section II question name at `specs/exam-format.md:38`. | pp23, 153 | Labels of 1 to 4 words; one 6-word run with numbers (section 2.7 row 54). | Source labels used as identifiers. R5 names unit and topic titles only, so these are listed for the owner. Not in the study PDFs. |
| N-11 | note | cross-reference to #103 | Section 2.8. | as listed there | 7 prose runs of 6 to 8 words in exam material. | Seen while scanning the built files. Outside this audit. |
| N-12 | note | cross-reference to #103 | `specs/calibration.yaml`: per-question sample metadata and 14 reworded scoring criteria. | pp156–191 | Read, not measured as prose. | Records the structure of the source's sample questions. Its text shares no prose run of 6 or more with the reference. |

## 11. Limits of this audit

- The AppImage was hashed, not unpacked or run. Its contents are covered through
  the kept web build, checked file by file against the pipeline's hash list, and
  through the pipeline's own record that the binary embeds that build.
- Interface strings inside the minified `app.js` were not itemised one by one.
  The file was scanned whole for runs shared with the reference (none of six
  words) and for study text (none).
- Reference text comes from two text extractions of the PDF. Text that exists
  only inside a reference image would be missed. Figures were compared by eye
  from rendered pages.
- PDF line numbers are not available; built locations are given by page. A line
  number in a source file can be off by one where a hyphenated line break was
  rejoined.
- The run classes were assigned by rule and then read; a different reader could
  move a few rows between Term and Prose. The verdicts in section 4 and the
  severities in section 10 are one reader's judgement under the stated rubric.
- The other auditor's report in this folder was not read.
