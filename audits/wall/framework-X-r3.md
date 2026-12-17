# Framework wall review X · round 3 · issue #19

**CERTIFY** for the reviewed content of [PR #127](https://github.com/junepark678/ap-cybersecurity-prep/pull/127). **APPROVE** from this reviewer. **No open content blockers.** X08, X09 and X10 are closed. All four additional observations from round 2 are resolved.

| Review detail | Value |
|---|---|
| Reviewer | Astra (X) · ROOM-DIRTY-AUDIT · 2026-12-17 |
| Reviewed head | `6d61e962e6e2e1197a51a124b8bc493ca9edb24d` |
| Round 2 baseline | `e6934343b6723b091acb844b21181bcd150abbbc` |
| Round 1 baseline | `d487547ce94933217d25603b8fb844795a824a94` |
| Reference | Fall 2026 course and exam description, PDF pages 1–192, counted from 1 |
| Evidence | Independent comparison using Git objects, a temporary archive, the reference and the earlier X measurements. No other reviewer's report consulted. No product edits or GitHub review submitted. |

**Gate status.** This report supplies one independent decision for [#19](https://github.com/junepark678/ap-cybersecurity-prep/issues/19). X07 remains the orchestrator's publication step. During this review, `main` at `ab8a87397b3434eda99227af2915be39506a2127` differed on U1–U5, E and B. The log at `docs/clean-room/wall-log.md` lines 1–4 had zero data rows. The gate still requires both independent passes for the matching files on `main`, a passing framework check there and one row per certified file with the main commit, sanitizer session, both certifiers and result. Any changed file requires a fresh check by both reviewers. This review does not authorize clean-room access by itself.

## Scope and longest shared runs

**Longest shared prose run 6 words. Zero runs of 8 or more outside titles, identifiers, terms and commands.** Examples of six-word runs occur at U1 line 197 against PDF 45, U3 line 19 against PDF 76 and U4 line 397 against PDF 110. The longest unfiltered run is **45 tokens**, all from 15 consecutive LO identifiers at K line 139. The same line reaches 33 tokens in the layout extraction alone.

The first ten rows cover all requested files. The final two are supporting framework schemas checked for continuity with round 2. Git blob IDs identify the exact bytes for the main comparison. Each maximum includes metadata, punctuation-separated fragments of codes and adjacent list values. Each line number points to a maximum in that file.

| Key | Repository file | Git blob | Raw maximum | Line | PDF | Kind |
|---|---|---|---:|---:|---:|---|
| U1 | `specs/framework/unit-1.yaml` | `3c47c82a678e13ce78f880d9a7b7dfb2de37bf5c` | 7 | 153 | 44 | Term list |
| U2 | `specs/framework/unit-2.yaml` | `d979fac947589a10ed1c04517316ab32068b8462` | 10 | 290 | 62 | Figure labels |
| U3 | `specs/framework/unit-3.yaml` | `c33db31e3c9d3414a7303a2abdd8e9aa58509ec1` | 11 | 355 | 86 | Rule syntax |
| U4 | `specs/framework/unit-4.yaml` | `a2193250fbfe0cf49471a3ec0eb63808cc07bf75` | 7 | 214 | 106 | Algorithm names |
| U5 | `specs/framework/unit-5.yaml` | `c92c3b60d1ee6f7cdfa486ff0d5cf9345cccd65a` | 13 | 465 | 140 | Command syntax |
| S | `specs/framework/skills.yaml` | `a5b47f5b1f408adeb64c39573ffc2e11a7eb163c` | 3 | 4 | 23 | Category metadata |
| R | `specs/framework/README.md` | `e003bd32f3fd2a6fea6bd6fb93b0992a365b2bae` | 2 | 3 | 114 | Incidental match |
| E | `specs/exam-format.md` | `6b8ce596b907cdb928d6733834a938be50285643` | 10 | 43 | 174 | Skill codes |
| B | `specs/scope-boundaries.md` | `554a978fa8ce046434bb2047dc8babdd7094fe7d` | 5 | 45 | 79 | Identifier sequence |
| K | `specs/calibration.yaml` | `eb0b5b957bb97dab3303ab5f48532a53e7cfa7f2` | 45 | 139 | 174 | LO codes |
| J | `schemas/framework.schema.json` | `2c2418d924f8b1c72f9634c13313d9971fc9620f` | 11 | 58 | 25 | Numbered category labels |
| JS | `schemas/framework-skills.schema.json` | `628dd010dbfaa1258727406083d75490f40d17b2` | 7 | 38 | 23 | Category labels |

I normalized Unicode with NFKC, lowercased text, split punctuation and compared contiguous ASCII alphanumeric tokens across line wraps. A fresh layout extraction matched the supplied text byte for byte. The second extraction preserved content order. I also separated curriculum columns and skill cells, checked OCR on pages 62, 111–113, 156, 164–165 and 172, and inspected Figure 2.1 visually. Ordered counts below use longest common subsequences with gaps. These are separate from contiguous runs.

**R5 passes.** Unit and topic titles are the only source wording retained as curriculum headings in the index, solely as identifiers. All 5 unit titles and 24 topic titles match. The four skill category labels, codes, technical names, mnemonic and command forms serve as identifiers or functional vocabulary. No LO or EK text is quoted. Zero of 414 full summaries matched source text. No copied sample question, answer choice, exhibit passage or scoring prose was found. On PDF 156–191, the longest prose match was 5 at U5 line 118 against page 164. The nine changed fields peaked at 4 against those pages.

All runs of 8 or more were accounted for. U2 line 290 has two adjacent label sequences of lengths 10 and 9 in Figure 2.1. U3 line 355 and U5 lines 465–466, 592–594 contain syntax. U5 line 171 is a topic title and lines 209–210 contain standard and statutory names. E line 43 and K lines 138–139 contain alignment codes. J line 58 contains numbered category names.

## Changes from round 2

The diff changes nine fields across five files. Two LO summaries and six EK records account for four paraphrases, four classification fields and a term list. The other 77 LO summaries and 329 EK records are unchanged. All IDs, source pointers, depths, command fields, hands-on tasks, topic metadata, skill records and supporting files are unchanged. The table reports each changed value's longest unfiltered match against all pages.

| Finding or note | Result | File and lines | PDF | Run | Evidence |
|---|---|---|---:|---:|---|
| X08 · 2.2.A.2 | CLOSED | U2 312, checked with 308, 315, 319 and B 43–44 | 63 | 4 | Holding the opener constant still yields two distinct results. Awareness and induced admission separate the classes. All five pointers agree. |
| X09 · 3.5.A.4 | CLOSED | U3 399–400, B 52–54 | 89 | 4 | Three sentences against two. The four inputs moved out of parentheses into the main clause in order 3, 4, 1, 2. The alert has its own sentence. The human decision and both outcomes remain. |
| X10 · 1.2.B | CLOSED | U1 99, 103, 109 | 42 | 3 | The objective calls for a mechanism. Both supporting EKs fit. |
| X10 · 4.2.D | CLOSED | U4 393, 395–443 | 110 | 3 | All five settings fit the objective, including the two covering exposure and reuse. |
| Phase order · 2.1.C.1 | RESOLVED | U2 107, 111, B 32–33 | 56–57 | 4, 2 | Six numbered labels and possible omissions remain. Neither field imposes a universal chronology. |
| Abbreviation · 2.1.F.2 | RESOLVED | U2 251, 254 | 60 | 2 | The singular identifier is present with the full term. The source uses its plural. The category agrees. |
| Risk factors · 5.1.C.4 | RESOLVED | U5 163–169, B 45–46 | 130 | 4 | The lower tier uses a typical combination of factors. The three relevant factors and the example agree with the source. |
| Abbreviation scope · 5.2.C.5 | RESOLVED | U5 281, 901, U3 567, B 59–62 | 76, 133–134 | 3 | Both meanings are identified. All four instructions now require disambiguation by full name. |

For X09, the opening sentence shares 9 of its 28 tokens in order with the 42-token source opening, down from 16 of 22. The whole entry shares 23 of 73 in order, previously 23 of 51. Its contiguous maximum against page 89 fell from 5 to 3. The four-token maximum comes from page 31. The operational sequence is intact without the earlier sentence tracking. This entry was checked in addition to the random sample.

## Earlier findings

| ID | Result | Pointers and evidence |
|---|---|---|
| X01 | CLOSED | U2 107, 111 · PDF 56–57. The opening retains 1 of 12 source tokens in order, down from 10 of 12 in round 1. The six labels, optional omissions, four aims and three asset classes remain. |
| X02 | CLOSED | U2 308 · PDF 63. The illustrations occur in reverse order, retaining at most one of three in sequence. The definition identifies intent. Paraphrase run 3. X08 covers the separate classification field. |
| X03 | CLOSED | U5 647 · PDF 147. Five sentences against three. Both alternatives precede the common test, and the three examples occur in reverse order. Run 2. |
| X04 | CLOSED | U2 284–290, 579 and B 40–42 · PDF 61–62. All six text labels, five figure groups and 16 bullet associations (1 + 3 + 4 + 4 + 4) are accounted for. The two examples within the first bullet remain distinct. The grouping must be specified. Conversion is excluded. No diagram is copied. |
| X05 | CLOSED | S 1–98, E 13–36, 42–43 · PDF 23, 154. All 16 records are present and checked, including six dual conditions and the separate 4.C condition. |
| X06 | CLOSED | `docs/clean-room/protocol.md` line 19 requires per-file recertification for every subsequent change, including corrections. |
| X07 | AFTER BOTH PASSES | The main comparison and wall-log entry requirements remain with the orchestrator under #19 as detailed above. No outstanding sanitizer request. |

## Completeness

**PASS.** `apcy framework check` ran from an archive of the reviewed head, exited 0 and emitted no notices. Independent Draft 2020-12 validation passed for the five units, skills and calibration. An independent comparison with PDF 40–151 found equal LO and EK ID sets, zero missing, extra or duplicate IDs, and a matching ID at each of the 414 source-page pointers. All 24 suggested-skill lists agree with their topic headers. The totals are 5 units, 24 topics, 79 LOs, 335 EK IDs and 16 skills.

| Unit | Topics | LOs | EKs | Taught | Named only | Classification fields | Command entries |
|---|---:|---:|---:|---:|---:|---:|---:|
| U1 | 5 | 13 | 40 | 39 | 1 | 5 | 0 |
| U2 | 4 | 15 | 76 | 75 | 1 | 16 | 0 |
| U3 | 5 | 16 | 68 | 67 | 1 | 25 | 4 |
| U4 | 4 | 16 | 71 | 71 | 0 | 6 | 0 |
| U5 | 6 | 19 | 80 | 77 | 3 | 6 | 17 |
| Total | 24 | 79 | 335 | 329 | 6 | 58 | 21 |

The six named-only entries are 1.3.A.2, 2.1.G.4, 3.3.A.3, 5.3.B.3, 5.4.C.1 and 5.4.C.2. Their depth fields are at U1 155, U2 289, U3 228 and U5 457, 573, 582.

**Taught commands.** All 21 entries in eight EKs are present. Counts include separate examples of a form. Commands confined to exhibits are outside the taught set. No reference commands were executed.

| Location | EK IDs | PDF | Entries | Check |
|---|---|---:|---:|---|
| U3 353–355, 362–364 | 3.4.D.2, 3.4.D.3 | 86–87 | 4 | Individual and ordered rule forms |
| U5 338–340, 354–358, 370–372 | 5.2.D.4, 5.2.D.6, 5.2.D.7 | 135–136 | 8 | Inspection and both permission notations |
| U5 464–466 | 5.3.B.4 | 140 | 2 | Paired symmetric operations |
| U5 590–594 | 5.4.C.3 | 144 | 4 | Key preparation and paired asymmetric operations |
| U5 773–776 | 5.6.D.2 | 150 | 3 | Three shell variants for file integrity |

U5 lines 842–866 document the filename differences and notation conventions. K line 160 describes a sample pattern to avoid. It adds no vocabulary prerequisite to U5 lines 350–359. The earlier removal of a scenario-only tool from B removed no taught item (PDF 125).

**Classification and boundaries.** No missing decision rule found. I checked B lines 6–26 for depth limits and 28–69 for classifications against the index, including rules carried in summaries and notes. The four three-tier risk classifications appear at U2 372–403, U3 91–135, U4 162–201 and U5 129–169 (PDF 65, 78–79, 105, 129–130).

| Coverage | Unit lines | PDF | Result |
|---|---|---|---|
| Pressure cues, public-network judgments and reviewer assignments | U1 13–73, 140–200, 279–303 | 40–41, 44–45, 48 | PASS |
| Tactics, actor classes, phases, treatment, control type and function, grouping, admission and placement | U2 13–290, 296–319, 409–562 | 55–64, 66–69 | PASS |
| Network categories, wireless choices, segmentation, rule precedence, monitoring choices and errors | U3 13–135, 141–366, 373–542 | 76–93 | PASS |
| Device and malware classes, authentication factors, service visibility, controls and evidence | U4 14–201, 208–443, 570–735 | 102–110, 117–120 | PASS |
| Data classes and states, access models, permission order, key roles, validation and indicators | U5 14–169, 176–374, 381–655, 662–838 | 127–151 | PASS |

### Skills

**16/16 PASS.** The 16 IDs, category numbers and titles, source pages, assessment flags and task descriptions agree with PDF 23 and 154. The summaries at E 13–36 and 42–43 are consistent. The category distribution is 4/4/4/4. Categories 1–3 are assessed in section I and 2–3 in section II. Category 4 has four unassessed records. All 16 source pointers are page 23. The run column measures each S paraphrase against the entire PDF. No skill description follows a copied sentence sequence.

Dual denotes both independent and AI-assisted performance. Individual/group denotes AI-supported collaboration in both settings. A dash means the skill carries no such condition.

| Skill | S lines | E line | Assessed | AI condition | Run | Verdict |
|---|---|---:|---|---|---:|---|
| 1.A | 3–8 | 21 | Yes | Dual | 3 | PASS |
| 1.B | 9–14 | 22 | Yes | — | 3 | PASS |
| 1.C | 15–20 | 23 | Yes | Dual | 2 | PASS |
| 1.D | 21–26 | 24 | Yes | Dual | 3 | PASS |
| 2.A | 27–32 | 25 | Yes | — | 3 | PASS |
| 2.B | 33–38 | 26 | Yes | — | 3 | PASS |
| 2.C | 39–44 | 27 | Yes | Dual | 2 | PASS |
| 2.D | 45–50 | 28 | Yes | Dual | 2 | PASS |
| 3.A | 51–56 | 29 | Yes | — | 2 | PASS |
| 3.B | 57–62 | 30 | Yes | — | 1 | PASS |
| 3.C | 63–68 | 31 | Yes | — | 1 | PASS |
| 3.D | 69–74 | 32 | Yes | Dual | 3 | PASS |
| 4.A | 75–80 | 33 | No | — | 2 | PASS |
| 4.B | 81–86 | 34 | No | — | 2 | PASS |
| 4.C | 87–92 | 35 | No | Individual/group | 3 | PASS |
| 4.D | 93–98 | 36 | No | — | 2 | PASS |

### Format and calibration

E lines 8–17 and 38–51 agree with PDF 153–155. Section I has 60 items, 80 minutes and 70% weight, with 25–40% per weighted category. Section II has one item, 50 minutes and 30% weight. The five task verbs and evidence requirements are represented. E lines 53–85 separate unpublished quantities and practice choices from source facts.

K lines 9–58 and 135–155 agree with the sample and alignment on PDF 156–191, especially page 174. Matches include all 22 MCQ skill and LO pairs, key totals 5/6/6/5, all six FRQ skill IDs, all 15 FRQ LO IDs and 14 binary criteria split 2/2/3/3/4. The recorded sample has 16 stimulus items and 7 in sets. The editorial demand split totals 2/14/6. All 11 examples at K 68–134 match their respective grammars.

## Random EK structure test

**60/60 PASS.** Python `random.Random(190024)` sampled 60 of 335 EKs without replacement in YAML encounter order across U1–U5. The next draw used the same generator for 20 of 79 LOs. Both samples were regenerated at the reviewed head and sorted for display. Three sampled EK records changed since round 2 (2.1.C.1, 2.1.F.2 and 2.2.A.2). The other 57 are identical.

The review compared sentence boundaries, clause functions, example order and placement. Fixed terms, formal classifications and necessary dependencies can explain parallel facts. No sampled entry retains a distinctive source sentence sequence. The line is the start of the paraphrase. The PDF column gives the source page for the ID. Runs are unfiltered maxima for that paraphrase across the whole reference, including technical terms. Ancillary fields were included in the file-level screen.

| EK | Unit and line | PDF | Run | Structure verdict |
|---|---|---:|---:|---|
| 1.1.B.1 | U1 37 | 40 | 2 | PASS |
| 1.1.C.3 | U1 71 | 41 | 3 | PASS |
| 1.2.B.1 | U1 103 | 42 | 4 | PASS |
| 1.3.C.2 | U1 191 | 45 | 3 | PASS |
| 1.4.A.5 | U1 236 | 47 | 5 | PASS |
| 1.4.B.3 | U1 264 | 47 | 3 | PASS |
| 2.1.A.3 | U2 32 | 55 | 2 | PASS |
| 2.1.A.8 | U2 62 | 55 | 2 | PASS |
| 2.1.C.1 | U2 107 | 56 | 4 | PASS |
| 2.1.D.5 | U2 179 | 58 | 4 | PASS |
| 2.1.F.2 | U2 250 | 60 | 4 | PASS |
| 2.2.A.2 | U2 308 | 63 | 3 | PASS |
| 2.2.A.6 | U2 334 | 64 | 4 | PASS |
| 2.2.B.1 | U2 344 | 64 | 5 | PASS |
| 2.2.C.3 | U2 392 | 65 | 2 | PASS |
| 2.3.B.5 | U2 455 | 67 | 3 | PASS |
| 2.3.B.8 | U2 473 | 67 | 2 | PASS |
| 2.4.A.3 | U2 500 | 68 | 3 | PASS |
| 2.4.C.2 | U2 552 | 69 | 3 | PASS |
| 3.1.A.4 | U3 40 | 77 | 6 | PASS |
| 3.1.B.3 | U3 63 | 77 | 3 | PASS |
| 3.1.C.4 | U3 116 | 79 | 5 | PASS |
| 3.2.A.4 | U3 167 | 81 | 5 | PASS |
| 3.3.B.1 | U3 235 | 82 | 3 | PASS |
| 3.3.B.4 | U3 253 | 83 | 5 | PASS |
| 3.4.A.1 | U3 268 | 85 | 3 | PASS |
| 3.4.B.1 | U3 297 | 85 | 5 | PASS |
| 3.5.A.1 | U3 379 | 89 | 4 | PASS |
| 3.5.A.3 | U3 392 | 89 | 4 | PASS |
| 3.5.B.3 | U3 421 | 90 | 3 | PASS |
| 3.5.C.1 | U3 438 | 90 | 5 | PASS |
| 3.5.D.4 | U3 490 | 92 | 5 | PASS |
| 4.1.B.3 | U4 98 | 104 | 2 | PASS |
| 4.1.C.2 | U4 120 | 104 | 3 | PASS |
| 4.2.A.5 | U4 255 | 107 | 2 | PASS |
| 4.2.A.6 | U4 264 | 107 | 2 | PASS |
| 4.2.B.2 | U4 284 | 107 | 3 | PASS |
| 4.2.B.6 | U4 318 | 108 | 2 | PASS |
| 4.2.B.7 | U4 327 | 108 | 2 | PASS |
| 4.2.D.1 | U4 397 | 110 | 6 | PASS |
| 4.3.A.2 | U4 464 | 114 | 3 | PASS |
| 4.3.A.3 | U4 473 | 115 | 3 | PASS |
| 4.4.B.3 | U4 648 | 119 | 4 | PASS |
| 5.1.A.1 | U5 21 | 127 | 3 | PASS |
| 5.1.A.3 | U5 38 | 127 | 3 | PASS |
| 5.1.B.3 | U5 67 | 128 | 4 | PASS |
| 5.1.B.4 | U5 74 | 128 | 2 | PASS |
| 5.1.B.5 | U5 82 | 128 | 3 | PASS |
| 5.2.C.2 | U5 259 | 133 | 5 | PASS |
| 5.2.D.3 | U5 324 | 135 | 5 | PASS |
| 5.3.A.4 | U5 411 | 139 | 3 | PASS |
| 5.3.B.3 | U5 451 | 140 | 3 | PASS |
| 5.4.A.2 | U5 489 | 142 | 3 | PASS |
| 5.4.B.4 | U5 543 | 143 | 6 | PASS |
| 5.5.A.3 | U5 626 | 146 | 2 | PASS |
| 5.5.B.2 | U5 647 | 147 | 2 | PASS |
| 5.6.A.2 | U5 678 | 148 | 2 | PASS |
| 5.6.C.2 | U5 738 | 149 | 3 | PASS |
| 5.6.C.3 | U5 748 | 149 | 3 | PASS |
| 5.6.D.2 | U5 767 | 150 | 2 | PASS |

## Fitness from the index alone

**20/20 PASS.** A pass means the indexed objective and its EKs supply enough evidence to write at least one bounded question with a defensible answer and a distinguishable wrong answer. The line identifies the LO followed by its EKs. PDF pages are trace pointers. No outside information was required for the fitness decision. Changes under 2.1.C, 2.1.F and 5.1.C preserve fitness. The two amended LO summaries in X10 were checked separately.

| LO | Unit and line | PDF | Fitness verdict | Discriminating facts available in the index |
|---|---|---:|---|---|
| 1.1.A | U1 13 | 40 | PASS | Time pressure and threatened consequences have distinct cues. |
| 1.1.B | U1 31 | 40 | PASS | Fear and curtailed deliberation explain different responses. |
| 1.2.C | U1 113 | 43 | PASS | Credential uniqueness and a second factor address separate weaknesses. |
| 1.4.A | U1 206 | 46–47 | PASS | Changes in language quality affect the value of warning signs. |
| 1.5.A | U1 279 | 48 | PASS | Three proposal types each have a designated human reviewer. |
| 1.5.B | U1 304 | 48–49 | PASS | Event volume, triage and response timing are linked. |
| 2.1.C | U2 101 | 56–57 | PASS | Six labels have distinguishing activities and permit omissions. |
| 2.1.F | U2 238 | 60 | PASS | Control type and function are separate classification axes. |
| 3.3.B | U3 229 | 82–83 | PASS | Isolation and local policy choices explain the benefit. |
| 3.4.B | U3 291 | 85–86 | PASS | Ordered rules and their fields determine the first applicable result. |
| 3.5.D | U3 464 | 91–92 | PASS | Cost, speed, false alarms and misses distinguish detector choices. |
| 3.5.E | U3 495 | 92–93 | PASS | Several network symptoms have distinct corroborating evidence. |
| 4.2.C | U4 333 | 109 | PASS | Factor classes distinguish independent factors from repeated ones. |
| 4.4.B | U4 625 | 118–119 | PASS | Resource constraints and endpoint importance affect selection. |
| 4.4.D | U4 685 | 119–120 | PASS | Account patterns and visibility limits bound the conclusion. |
| 5.1.C | U5 129 | 129–130 | PASS | Sensitivity, protection and exposure support a tier with reasons. |
| 5.2.D | U5 302 | 134–136 | PASS | Class order, bit weights and mode changes determine the result. |
| 5.3.A | U5 381 | 139–140 | PASS | Key count and reversibility distinguish confidentiality mechanisms. |
| 5.4.A | U5 475 | 142 | PASS | Ownership and direction identify the required key. |
| 5.5.B | U5 631 | 147 | PASS | Two responses to invalid input share an explicit acceptance test. |
