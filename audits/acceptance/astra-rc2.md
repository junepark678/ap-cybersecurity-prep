**CONFIRM WITH CORRECTIONS**

# Astra’s independent confirmation for #104

I checked [the summary](../SUMMARY.md) at `be62f0d5c201bc2c09d623bbf9f3db913bb2f20e` against the reports, issue bodies, rulings and release records. The corrections below affect how the evidence is reported. **No blocking finding remains open.** My verdict covers the audit criteria in this report. I did not consult the other auditor’s confirmation.

## Corrections

Summary lines refer to that commit. Report references use the audit name, round and line. The [code](../code/), [visual](../visual/), [text](../text/) and [questions](../questions/) directories contain the corresponding `astra-rc1.md` and `astra-rc2.md` files. I name Fable explicitly when using that auditor’s evidence.

| # | Summary line | What it says | What the evidence says | Correction |
|---|---|---|---|---|
| 1 | 3 | Both auditors confirmed the summary. | This confirmation is conditional. The #101–103 closing comments described confirmation as in progress. | Record each actual verdict and the revision it covers. |
| 2 | 22, 282 | Each blocking group is one finding to file. | Questions rc-1 L53, 153 defines each pattern row as a finding keyed by group and row. The register contains 250 such keys. | Count 250 individual blocking findings grouped into seven families for handling together. The totals at L18 and L276 stand. |
| 3 | 37 | Every rc-2 report records HEAD twice. | All four Astra reports do. Fable questions rc-2 L19 records the initial HEAD and describes the sole report commit. Its parent is indeed `dc11b1d7`. | Distinguish that parent check from an explicit after-reading in the report. |
| 4 | 78, 89 | The prose accounts for one idiom and one label set and treats the notes together as accepted. | Code rc-1 L175–177, 549–552 gives three icon notes (03, 05, 06), two idioms (01, 07) and two label/prose notes (02, 08). Note 05 covers two pairs. Code rc-2 L9, 135 identifies 08 as resolved with F-09. | Use the seven notes counted correctly at L62. Separate A100-08’s four reworded sites from the unchanged notes. |
| 5 | 83, 354 | The longest run against the script is 14 tokens. The scope table lists 37 pairs above threshold without naming the scanner. | Code rc-2 L113, 125 gives 14 for the shared writer, 15 for the probe’s existing loops and 11 for its encoder. No pair reached 15% normalized Dice. Three passed the secondary screen. Fable code rc-2 L21–23 supplies 37. | Qualify 60 to 14 as the base versus new writer comparison. Attribute 37 to Fable. |
| 6 | 126 | Four #325 sentences are followed by a count of four original and one generic. | Visual rc-2 L21–25 and the #101 delta ruling give three original and one generic for #325. The original caption belongs to #316. | State the four-entry subtotal separately from the five-entry total. |
| 7 | 136, 500 | AS-03 lists the break skip, early end and Section II decisions. | Visual rc-1 L36 covers evidence gaps for S2, S8, S9 and O2. L73 records the deviations and design decisions. The later #101 ruling repeats the attribution error. | Cite L73 for the decisions and retain AS-03 for the evidence limitation. |
| 8 | 191, 260 | The ruling gives common standard sizes as the reason for accepting T2 and T4. | Text rc-1 L67 gives that observation for T2 only. L68 concerns algorithm order. The #317 acceptance list gives no separate rationale. The hash examples were subsequently revised under the overlapping definition work (text rc-2 L40, 132, 171, 179). | Attribute the size observation to T2’s report. Distinguish initial acceptance of T4 from later edits to the same locations. |
| 9 | 191, 261–262 | W13–W16 are all answer explanations and the notes appear to have stayed unchanged. | Text rc-1 L76–78 places W16 in Exam 4 E(ii) scoring guidance. #317 uses the broader label. W5 was resolved with the scanner change (text rc-2 L38), W14 with Q11 and W16 with Part E (questions rc-2 L52–53, 70, 109). | Preserve #317’s below-threshold and #103 rationale. Identify W16 as a scoring example and distinguish initial acceptance from later changes. |
| 10 | 212 | A09 concerns lists reversed or rotated. | Text rc-2 L63, 134 covers eight retained selections. Several reversed or rotated. At F1:285 both settings occur together in source order. | Describe retained selections, including the source-order exception. |
| 11 | 219, 357 | #331 changed eight paths. | Text rc-2 L144–152 covers eight paths under `study/` and `specs/`. The commit also changes `tests/test_reference_crypto_logs.py`. | Qualify eight as the audited paths. The 37 resulting lines are correct. |
| 12 | 237, 243 | Fable rates seven resolved and two as notes. A12 gives the measurements for the nine lines. | The #102 ruling gives that shorthand. Fable text rc-2 L474–495 shows seven resolved, one new note (F1:103) and one partly resolved (F5:640). L582 covers only those last two of the nine. L583 also notes residue in two resolved lines. | Use the row verdicts and cite the full table for the nine measurements. Keep the acceptance and its reasons. |
| 13 | 278, 485 | All 257 records changed and unchanged material was never revisited. | Questions rc-2 L13, 36–41 and [CSV L13](../questions/astra-rc2-items.csv#L13) include unchanged Exam 5 source 1 as context. | Report 256 changed records (255 theme only, one none) plus one theme-only context record. The 257-record class totals stand. |
| 14 | 340 | The joint ruling groups Astra R1 with Exam 1 Parts C–E. | Questions rc-1 L64, 143, 533–535 limits R1 to the three Part C points. Fable F-03 covers C–E. The #103 ruling combines their scopes. | Retain the stated reason and assign C alone to R1, as L303 does. |
| 15 | 343–344 | The notes are accepted as single-auditor observations. The port example is the cited residual overlap. | Questions rc-1 L73, 89, 91 and rc-2 L52 show N2’s Q11 occurrence was reworked with Fable F-08. For Q02, rc-2 L70, 109 locates the five exact tokens in the scoring note. Earning examples peak at four. | Exclude the fixed N2/V6 occurrence from blanket acceptance. Distinguish the residual scoring note from the examples in the joint ruling. |
| 16 | 397 | Each exam has 322 rows per engine. The network was off throughout. | The #104 comment’s table heading conflicts with its 405 + 400 rows per engine. [The sweep plan](../../app/e2e/sweep/plan.ts#L104) counts 80 targets at two viewports plus one sitting per exam per engine. The comment exempts the frozen install. | State 161 per exam per engine, 322 per exam across both, 805 per engine and 1,610 total. Include the install exception. |
| 17 | 403 | The eight runs repeated at the record commit. | [The candidate record](../../release/CANDIDATE.md) names `ffd41855`. Its child `26e2ea2f` changes only the record. L436 gives the correct run commit. | Attach the eight runs to `ffd41855` and the record to `26e2ea2f`. |
| 18 | 483 | The rc-2 account gives 42 of 240 problems read fully without identifying the auditor. | Fable questions rc-2 L273 reports that sample. Astra questions rc-2 L86–89 checks every problem and answer by template and instance, with all 40 files regenerated in memory. | Attribute 42 to Fable and state Astra’s coverage separately. |
| 19 | 498 | No resemblance to any project was found. | The #100 correction repeats this claim. Code rc-1 L5, 548–552 documents real similarities, including the identical short chevron path. The two MIT file entries are accurate. | Report no concerning code pair or blocking finding. Retain the measured similarities and the corrected licence count. |
| 20 | 504 | The group table implies at least 11 review rows and the report cannot confirm ten. | Questions rc-1 L153 defines the register key. L251 flags Q33. L471 gives the accompanying stimulus no finding key. L533–535 flags three R1 rows. R2–R8 each flag one. | Remove the discrepancy. The embedded register proves 3 + 7 = 10, without a separate CSV. |
| 21 | 508 | Issues #101–103 still await closure after staging and comparison. | GitHub now shows all three closed, each with a comment confirming the candidate comparison. | Update the issue states. #104 itself was open during this review. |

## Report and ruling checks

I resolved all 247 linked file-and-line references from the pinned Git objects, including 108 links to 99 distinct Astra audit targets. Every visible line number matched its anchor and existed. The original reports are at `a065e9ed` in the candidate’s history. The two appended text reports match their linked revisions `ea135ad3` and `33fc1567` byte for byte. I followed the linked issues and comments and checked all nine linked PRs as merged. The following review covers each Astra statement outside the corrections above. Severity triples are blocking / should-review / note.

| Summary lines | Result against the reports |
|---|---|
| 7, 15–20, 30–33, 37, 43–51 | The Astra methods, candidate identity, before/after checks, comparison base and audited commits agree. The method table combines both auditors’ coverage. Astra’s initial code corpus is defined at code rc-1 L27–33. The rc-2 pass includes the changed developer scripts. |
| 55–91, 354, 467–468, 498, 502 | Code **0/1/7 → 0/0/0**. Four icon findings, two idioms and two label/prose findings. The seven projects, asset result, A100-07’s 33 tokens, A100-04’s location and #100 generic three-point-grid ruling agree. The #100 functional-label and common-idiom rationale matches the remaining notes. #325 resolved both filed items. The four two-word maxima are in L139–142 below the linked L135. The hash limitations, two exclusions and scope boundary agree. |
| 93–137, 355, 472–473, 500 | Visual **0/2/1 → 0/0/0**. AS-01 and AS-02 are fidelity differences accepted under R11. AS-03 is an evidence note. The owner-mark result, incidental matches, four unavailable comparators, caption quotation and original rating agree. For the absence of a fresh browser or container run, add rc-1 L18 to L36. |
| 139–191, 245–267, 477 | Text **2/15/14**. All four class splits and rc-1 locations agree for E1–E4, T1–T4, S1–S5 and W1–W18. W1 falls from ten to three. The resolved W2–W4, W11, E1, E2, E4 and T3 rows agree, including the separate Fable A04 ruling. #317 lists the other notes without individual reasons. For runtime and extraction limits, add rc-1 L33 to the image limitation at L377. |
| 193–215, 251–267, 356, 478, 503 | Text delta **0/10/1**. I counted 51 resolved, 12 partly resolved and five unresolved in 68 rows before the additional checks. A01–A10 classes, locations and referral to #331 agree. A11 is a mixed term and connective, resolved at re-check L165. The quoted scope limit is exact. The 72-row checklist belongs to Fable. |
| 48, 149, 217–243, 252, 263, 357 | #331 **0/5/0**. I counted 11 resolved, seven partly resolved, one unresolved and 18 new lines. A12–A16 have the listed classes and nine locations. Only F4:598 among the 18 new lines drew a finding. All seven retained six-plus runs disappeared. Three pre-existing raw sixes remain excluded. The #102 ruling accepts the five findings on the stated grounds of short runs, same-code coverage, tested facts and the accuracy cost of further revision. |
| 269–314, 336–346, 482, 504–506 | Questions rc-1 **250 rows in seven groups / ten rows in eight groups / two notes**. I counted 374 none, 1,086 theme only, 250 pattern and zero near-copy across 1,710 rows. B1–B7, R1–R8, N1 and N2 match their table locations and classes. R1’s generic progression, R4’s theme-only overlap on an unopened exam and the single-auditor theme rationale for R3 and R5–R8 match #103. #318 mislabels R7 as a note, correctly disclosed at L309 and L505. OCR and artifact limits agree (rc-1 L7, 28). |
| 278, 314–346, 358, 398, 483, 506 | Questions delta **0/0/2**. All nine resolutions, the quotation, rework descriptions, hashes and 40-file comparison agree. Q01 has 29 table-boundary matches of 6–9 tokens and no six-word prose match. The #103 comment’s broader wording is imprecise as L506 records. The comment calls the headings theme only. L506 supplies the S-16 analogy. Q02’s acceptance reasons match the ruling. |
| 362–392, 509 | The five hash identities, stage counts and re-entry rounds agree with the ledgers. Astra batch r6 L1–13, 125–143 and the ledger entry confirm the reviewed commit, nine fixed findings, 100/100 and 11 agreements after `11705194`. |

## #104 audit criteria

**Closed fixes and named re-audits pass.** I checked the issue states directly. Each row below identifies the resolved finding, its closed fix and the rc-2 report lines. For #103 the group sizes account for every blocking key.

| Audit and blocking findings | Closed fix | Re-checked commit | Resolution evidence |
|---|---|---|---|
| #100, neither auditor had a blocker | None needed | `d5989098` | Code Astra L9 and Fable L16–19. #325 also closed. |
| #101 Fable F-01 | #316 | `d5989098` | Visual Astra L9, 21 and Fable L22, 167 |
| #102 Fable B-01, Astra E3 and T1 | #317 | `d5989098` | Text Astra L27–29 and Fable L138–140, 382. No new blocker at `8de68421`. |
| #103 Astra B1, B2 (one each) | #318 | `dc11b1d7` | Questions Astra L49–50 and Fable L75–76 |
| #103 Astra B4 (three) | #319 | `dc11b1d7` | Questions Astra L53 and Fable L79 |
| #103 Astra B5 (four) | #320 | `dc11b1d7` | Questions Astra L54 and Fable L80 |
| #103 Astra B3 (one), B6 and B7 (120 each), Fable F-01 on the B6 family | #321 | `dc11b1d7` | Questions Astra L55–57 and Fable L81–83 |

- **Open blockers — pass.** Zero for either auditor after the re-audits. The remaining #331 items are should-review findings with an explicit ruling.
- **Structure and links — pass.** Sections 2.1–2.4 each give a linked severity and class table, findings and dispositions.
- **Re-runs — pass.** Sections 3.1–3.4 list all four delta audits, #331, the full councils for Exams 2, 4 and 5, the batch gate and blind re-solves, the two-engine sweep and the drill regeneration. The sweep ran at `04f081f0`. Its child `ffd41855` changes only `tests/test_study_pdf.py`.
- **Reporting boundary — pass.** L5 and the rest of the summary give no legal advice and make no claim of legal clearance, non-infringement, fair use or redistribution rights.

## Candidate comparisons

I ran the three requested `git diff --stat` commands to `ffd41855178f283d0d18d54303385d3edbce241e`, the peeled `rc-2` tag. All three returned successfully with empty output.

| From | Paths | Result |
|---|---|---|
| `d598909801a5a26adf756d07d6b09a9ea52c7618` | `app/` | Unchanged |
| `8de6842180f1c2b44d8ac81a1e2027fd522d8ada` | `study/ specs/` | Unchanged |
| `dc11b1d7f864992517eec2e13e2a1ed9ee76d5c7` | `exams/ study/drills/ tools/apcy/drills/` | Unchanged |

**Eight-path check — pass.** The requested `git diff --name-only` from `d5989098` to `8de68421` under `study/ specs/` returned exactly the paths covered by the #331 re-check.

```text
specs/framework/unit-1.yaml
specs/framework/unit-2.yaml
specs/framework/unit-3.yaml
specs/framework/unit-4.yaml
specs/framework/unit-5.yaml
study/checklist.md
study/reference/crypto-and-hashing.md
study/reference/log-indicators.md
```

All requested comparison checks were possible from the records. I did not rerun product builds, CI, the sweep or the council, or independently certify the remaining release-management criteria.

## Re-check of the applied corrections (77b353f8)

**DO NOT CONFIRM**

Twenty corrections are applied. Correction 8 still needs a change to the attribution and two links. This affects the summary only. No blocking audit finding has reopened.

| # | Summary lines at `77b353f8` | Status | Check against the evidence |
|---|---|---|---|
| 1 | 3 | Applied | The conditional verdicts refer to `be62f0d5`. |
| 2 | 22, 286 | Applied | The register has 250 individually keyed blocking findings in seven families. |
| 3 | 37 | Applied | All four Astra reports give both HEAD checks. The exception for Fable’s questions report is explicit. |
| 4 | 78, 89 | Applied | The seven notes include A100-08, resolved at four sites under #325. Six remain unchanged. |
| 5 | 83, 358 | Applied | The writer went from 60 to 14 exact tokens. The probe and encoder peak at 15 and 11. Fable counted 37 pairs. None reached Astra’s 15% threshold. |
| 6 | 127 | Applied | #325 accounts for three original strings and one generic string. #316 adds the original caption. |
| 7 | 137, 505 | Applied | Visual rc-1 L73 records the decisions. AS-03 at L36 records the four evidence gaps. The summary flags the #101 ruling’s attribution error. |
| 8 | 193, 262 | Applied in part | The T2 and T4 descriptions and later changes agree with the reports. L262 still misstates the ruling and links twice to a revision predating the re-check. |
| 9 | 193, 263–264 | Applied | The #317 rationale remains. W16 is scoring guidance. The later changes to W5, W14 and W16 are explicit. |
| 10 | 214 | Applied | A09 covers eight retained selections, including the source-order pair at F1:285. |
| 11 | 221, 361 | Applied | The eight audited paths produced 37 lines. The ninth path was a test outside the audit. |
| 12 | 239–245 | Applied | The nine row verdicts are seven resolved, one partly resolved and one new note. R.3 supplies the measurements. The #102 ruling’s shorthand and reasons are distinguished. |
| 13 | 282, 488, 490 | Applied | The 256 changed rows comprise 255 theme only and one none. Exam 5 source 1 adds one unchanged theme-only row. |
| 14 | 344 | Applied | The joint ruling’s reason remains. R1 covers only the three Part C points. |
| 15 | 347–348 | Applied | #318 resolved N2/V6. Q02’s five exact tokens occur in the scoring note. The earning examples peak at four. |
| 16 | 401 | Applied | The sweep counted 161 rows per exam per engine, 322 per exam, 805 per engine and 1,610 overall. The frozen install exception is explicit. |
| 17 | 407 | Applied | The eight runs belong to `ffd41855`. Its child `26e2ea2f` changed only the record. |
| 18 | 488 | Applied | The 42-problem sample belongs to Fable. Astra checked all 240 problems and answers and regenerated all 40 files in memory. |
| 19 | 503 | Applied | The summary qualifies the #100 correction, preserving both MIT entries, the measured chevron similarity and the absence of concerning code pairs or blockers. |
| 20 | 509 | Applied | R1 has three keys and R2–R8 have one each. R8 flags Q33 alone. The register confirms ten. |
| 21 | 513 | Applied | The recorded closures of #101–103 and the timing of #104 agree with the original confirmation. |

The earlier qualifications about #318 calling R7 a note and the #103 comment overlooking Q01’s 29 table matches remain accurate at L313 and L510–511. No other edit in the diff misstates an Astra report. The two additional citation suggestions above (visual rc-1 L18 and text rc-1 L33) remain unapplied at L476 and L481. Both statements are accurate.

### Remaining inaccuracy and exact replacement

The [#102 ruling](https://github.com/junepark678/ap-cybersecurity-prep/issues/102#issuecomment-7882564188) mentions standard key sizes and notes generally. It does not name T4. [#317](https://github.com/junepark678/ap-cybersecurity-prep/issues/317) lists both items without giving the size rationale. The linked text report at `a065e9ed` ends at L138. I verified L171 and L179 at `ea135ad3`.

Replace the whole bullet at L262 with the following Markdown.

```markdown
- **Standard key sizes and the order of the hash-tool examples (Astra T2, T4).** #317 accepted both as is without giving a reason for either. The #102 ruling mentions standard key sizes and refers generally to the notes. Astra’s `rc-1` report says common standard sizes constrain the examples for T2 ([L67](https://github.com/junepark678/ap-cybersecurity-prep/blob/a065e9ed1fee240c9d49707c9c7f79b724c4c985/audits/text/astra-rc1.md#L67)). T4 concerns the order of algorithm names ([L68](https://github.com/junepark678/ap-cybersecurity-prep/blob/a065e9ed1fee240c9d49707c9c7f79b724c4c985/audits/text/astra-rc1.md#L68)). Later work on the hash definition also revised the examples at T4’s locations. Astra rated that work partly resolved at `rc-2` ([L40](https://github.com/junepark678/ap-cybersecurity-prep/blob/a065e9ed1fee240c9d49707c9c7f79b724c4c985/audits/text/astra-rc2.md#L40)) and resolved both locations after #331 ([L171](https://github.com/junepark678/ap-cybersecurity-prep/blob/ea135ad32633ca289d8c02d34635d63b97b0529b/audits/text/astra-rc2.md#L171), [L179](https://github.com/junepark678/ap-cybersecurity-prep/blob/ea135ad32633ca289d8c02d34635d63b97b0529b/audits/text/astra-rc2.md#L179)).
```

## Final check (9b6820f9)

**CONFIRM**

Summary line 262 matches the proposed replacement byte for byte, all five links point to the cited findings, and the only other edit clarifies Fable’s S-04 location without changing any claim about Astra’s reports.
